import logging
from models import (
    db, Job, JobStatus, Application, AppStatus,
    Company, ReviewStatus, Student, Hire
)
from datetime import datetime, date
from controllers.doc_ops import DocService
from cache import fetch_cached as cache_get, store_cached as cache_set, drop_cache as cache_delete

logger = logging.getLogger('portal')
doc_svc = DocService()

# allowed state transitions for an application
#   applied -> shortlisted or rejected
#   shortlisted -> interview or rejected
#   interview set -> offer issued or rejected
# once offered, the student either accepts or declines (handled separately)
VALID_NEXT = {
    AppStatus.APPLIED: [AppStatus.SHORTLISTED, AppStatus.REFUSED],
    AppStatus.SHORTLISTED: [AppStatus.REFUSED, AppStatus.INTERVIEW_SET],
    AppStatus.INTERVIEW_SET: [AppStatus.OFFER_ISSUED, AppStatus.REFUSED],
}


def _missing(label, ident):
    raise LookupError(f'{label} #{ident} not found')


def _iso(d):
    return d.isoformat() if d else None


class HireService:

    # ── Job listing ──────────────────────────────────────────────────────

    def browse(self, student_view=False):
        key = 'jobs:public' if student_view else 'jobs:admin'
        cached = cache_get(key)
        if cached is not None:
            return cached

        if student_view:
            rows = Job.query.filter_by(phase=JobStatus.ACTIVE).join(
                Company
            ).filter(Company.is_blocked == False)
        else:
            rows = Job.query.all()

        data = {'jobData': [{
            'id': o.id, 'title': o.role_label, 'status': o.phase.value,
            'employer': o.company.user.name,
            'deadline': o.deadline.isoformat(),
            'vacancies': o.slot_limit, 'required_skills': o.skill_req
        } for o in rows]}

        if rows:
            cache_set(key, data, 600)
        return data

    def detail(self, oid, as_company=False, company_id=None, as_student=False, student_id=None):
        job = Job.query.get(oid)
        if job is None:
            _missing('Job', oid)
        if as_company and job.company.id != company_id:
            raise PermissionError('Unauthorized')

        if as_student:
            app = Application.query.filter(
                Application.job_id == oid,
                Application.student_id == student_id
            ).first()
            app_info = (
                {'id': app.id, 'status': app.stage.value}
                if app else 'NA'
            )
        else:
            app_info = [{
                'id': a.id, 'candidate_id': a.student_id,
                'candidate_name': a.student.user.name,
                'gpa': a.student.grade_avg,
                'submitted_at': _iso(a.registered_on),
                'status': a.stage.value
            } for a in job.applications]

        return {
            'id': job.id,
            'employer_name': job.company.user.name,
            'employer_id': job.company.id,
            'title': job.role_label,
            'description': job.description,
            'deadline': _iso(job.deadline),
            'required_skills': job.skill_req,
            'vacancies': job.slot_limit,
            'min_gpa': job.grade_floor,
            'eligible_branches': job.valid_fields,
            'eligible_graduation_years': job.valid_batches,
            'status': job.phase.value,
            'created_at': _iso(job.posted),
            'enrollments': app_info
        }

    def create(self, company_id, payload):
        company = Company.query.get(company_id)
        if company.is_blocked:
            raise PermissionError('Suspended companies cannot post')
        if company.review_flag != ReviewStatus.CLEARED:
            raise PermissionError('Company not cleared for posting')

        job = Job(
            company_id=company_id,
            role_label=payload['title'],
            description=payload['description'],
            deadline=datetime.fromisoformat(payload['deadline']),
            slot_limit=int(payload['vacancies']),
            skill_req=payload['required_skills'],
            grade_floor=float(payload['min_gpa']),
            valid_fields=payload['eligible_branches'],
            valid_batches=payload['eligible_graduation_years']
        )
        db.session.add(job)
        db.session.commit()
        cache_delete('jobs:admin')
        logger.info(f'company {company_id} created job "{payload["title"]}" (pending)')
        return 'Job created. Pending admin review.'

    def review_job(self, oid, new_phase, is_admin=False):
        job = Job.query.get(oid)
        if job is None:
            _missing('Job', oid)
        try:
            parsed = JobStatus(new_phase)
        except ValueError:
            raise ValueError('Invalid phase')

        allowed = [JobStatus.ACTIVE, JobStatus.DECLINED, JobStatus.FROZEN]
        if parsed not in allowed:
            raise ValueError('Invalid phase transition')

        if is_admin and parsed == JobStatus.DECLINED:
            job.phase = parsed
            db.session.commit()
            cache_delete('jobs:public', 'jobs:admin')
            return {'message': f'Job status → {parsed.value}'}

        if is_admin and job.phase == JobStatus.PENDING_REVIEW and parsed == JobStatus.ACTIVE:
            job.phase = parsed
            db.session.commit()
            cache_delete('jobs:public', 'jobs:admin')
            return {'message': f'Job status → {parsed.value}'}

        if not is_admin and job.phase == JobStatus.ACTIVE and parsed == JobStatus.FROZEN:
            job.phase = parsed
            db.session.commit()
            self._reject_rest(oid)
            cache_delete('jobs:public', 'jobs:admin')
            return {'message': 'Job frozen'}

        raise ValueError('Invalid transition')

    def edit(self, company_id, oid, payload):
        job = Job.query.get(oid)
        if job is None:
            _missing('Job', oid)
        if job.company_id != company_id:
            raise PermissionError('Unauthorized')

        fields = {
            'title': 'role_label',
            'description': 'description',
            'deadline': 'deadline',
            'vacancies': 'slot_limit',
            'required_skills': 'skill_req',
            'min_gpa': 'grade_floor',
            'eligible_branches': 'valid_fields',
            'eligible_graduation_years': 'valid_batches',
        }
        changed = False
        for front, col in fields.items():
            val = payload.get(front)
            if val is not None:
                if col == 'deadline':
                    val = datetime.fromisoformat(val)
                elif col == 'slot_limit':
                    val = int(val)
                elif col == 'grade_floor':
                    val = float(val)
                setattr(job, col, val)
                changed = True
        if changed:
            if job.phase == JobStatus.FROZEN and job.slot_limit > 0:
                job.phase = JobStatus.ACTIVE
            db.session.commit()
            cache_delete('jobs:public', 'jobs:admin')
            return 'Job updated.'
        return 'Nothing to update.'

    def freeze(self, company_id, oid, new_phase):
        job = Job.query.get(oid)
        if job is None:
            _missing('Job', oid)
        if job.company_id != company_id:
            raise PermissionError('Unauthorized')
        try:
            parsed = JobStatus(new_phase)
        except ValueError:
            raise ValueError('Invalid phase')
        if job.phase == JobStatus.FROZEN:
            raise ValueError('Cannot modify a frozen job')
        if job.phase != JobStatus.ACTIVE:
            raise ValueError(
                f'Job is {job.phase.value}; only ACTIVE can be frozen'
            )

        if parsed == JobStatus.FROZEN:
            job.phase = parsed
            db.session.commit()
            count = self._reject_rest(oid)
            cache_delete('jobs:public', 'jobs:admin')
            return {
                'message': (
                    f'Job frozen. {count} applications auto-refused.'
                )
            }
        raise ValueError('Only freeze is allowed')

    def _reject_rest(self, oid):
        # when a job is frozen, auto-reject all pending applications
        # except those where the student already accepted the offer
        # TODO: maybe send notification emails here later
        pending = Application.query.filter_by(job_id=oid).filter(
            Application.stage != AppStatus.OFFER_ACCEPTED
        ).all()
        count = 0
        for app in pending:
            if app.stage != AppStatus.REFUSED:
                app.stage = AppStatus.REFUSED
                app.remarks = 'Position closed'
                count += 1
        db.session.commit()
        logger.info(f'auto-refused {count} applications for job {oid}')
        return count

    # ── Application management ──────────────────────────────────────────

    def list_all(self, as_student=False, student_id=None, as_company=False, company_id=None):
        if as_student:
            rows = Application.query.filter_by(student_id=student_id).all()
        elif as_company:
            rows = Application.query.join(Job).filter(
                Job.company_id == company_id
            ).all()
        else:
            rows = Application.query.all()

        return {'appData': [{
            'id': r.id,
            'candidate_name': r.student.user.name,
            'employer_name': r.job.company.user.name,
            'vacancy_id': r.job_id,
            'job_title': r.job.role_label,
            'submitted_at': _iso(r.registered_on),
            'status': r.stage.value
        } for r in rows]}

    def get_one(self, rid, as_company=False, company_id=None, as_student=False, student_id=None):
        app_rec = Application.query.get(rid)
        if app_rec is None:
            _missing('Application', rid)
        if as_company and app_rec.job.company_id != company_id:
            raise PermissionError('Company access denied')
        if as_student and app_rec.student_id != student_id:
            raise PermissionError('Student access denied')

        return {
            'id': app_rec.id,
            'candidate_id': app_rec.student_id,
            'candidate_name': app_rec.student.user.name,
            'candidate_email': app_rec.student.user.email,
            'gpa': app_rec.student.grade_avg,
            'department': app_rec.student.study_field,
            'skills': app_rec.student.skill_list,
            'resume_file': app_rec.student.cv_document,
            'vacancy_id': app_rec.job_id,
            'job_title': app_rec.job.role_label,
            'description': app_rec.job.description,
            'employer_name': app_rec.job.company.user.name,
            'employer_id': app_rec.job.company.id,
            'submitted_at': _iso(app_rec.registered_on),
            'status': app_rec.stage.value,
            'interview_date': _iso(app_rec.interview_at),
            'interview_location': app_rec.meeting_venue,
            'salary': app_rec.compensation,
            'joining_date': _iso(app_rec.start_date),
            'feedback': app_rec.remarks,
            'offer_file': app_rec.offer_doc
        }

    def job_apps(self, company_id, oid):
        job = Job.query.get(oid)
        if job is None:
            _missing('Job', oid)
        if job.company_id != company_id:
            raise PermissionError('Unauthorized')

        rows = Application.query.filter_by(job_id=oid).all()
        return {'appData': [{
            'id': a.id, 'candidate_name': a.student.user.name,
            'candidate_id': a.student_id, 'gpa': a.student.grade_avg,
            'department': a.student.study_field,
            'submitted_at': _iso(a.registered_on),
            'status': a.stage.value
        } for a in rows]}

    def update_status(self, company_id, payload, rid):
        app_rec = Application.query.get(rid)
        if app_rec is None:
            _missing('Application', rid)
        if app_rec.job.company_id != company_id:
            raise PermissionError('Unauthorized')
        if app_rec.job.company.is_blocked:
            raise PermissionError('Company is blocked')
        if app_rec.student.is_blocked:
            raise PermissionError('Cannot update a blocked student')

        target = payload['status']
        try:
            target = AppStatus(target)
        except (ValueError, KeyError):
            raise ValueError('Invalid stage')

        if app_rec.stage not in VALID_NEXT:
            raise ValueError(f'Cannot advance from {app_rec.stage.value}')
        if target not in VALID_NEXT[app_rec.stage]:
            raise ValueError(
                f'Invalid: {app_rec.stage.value} → {target.value}'
            )

        if target == AppStatus.OFFER_ISSUED:
            salary = payload.get('salary')
            join_date = payload.get('joining_date')
            if not salary or not join_date:
                raise ValueError('Salary and joining date required')
            app_rec.compensation = int(salary)
            app_rec.start_date = date.fromisoformat(join_date)

        app_rec.stage = target
        if payload.get('feedback') is not None:
            app_rec.remarks = payload['feedback']

        if target == AppStatus.OFFER_ISSUED:
            fname = doc_svc.build_offer(app_rec)
            app_rec.offer_doc = fname

        db.session.commit()
        return {'message': f'Stage → {target.value}'}

    def schedule(self, company_id, rid, payload):
        app_rec = Application.query.get(rid)
        if app_rec is None:
            _missing('Application', rid)
        if app_rec.job.company_id != company_id:
            raise PermissionError('Unauthorized')
        if app_rec.job.company.is_blocked:
            raise PermissionError('Company blocked')
        if app_rec.student.is_blocked:
            raise PermissionError('Student blocked')
        if app_rec.stage != AppStatus.SHORTLISTED:
            raise ValueError('Only shortlisted applications can get interviews')

        app_rec.interview_at = datetime.fromisoformat(payload['interview_date'])
        app_rec.meeting_venue = payload['interview_location']
        app_rec.stage = AppStatus.INTERVIEW_SET
        db.session.commit()
        return {'message': 'Interview scheduled'}

    def apply(self, oid, student_id):
        job = Job.query.get(oid)
        student = Student.query.get(student_id)

        if job is None or job.phase != JobStatus.ACTIVE:
            _missing('Job', oid) if job is None else None
            raise LookupError('Job unavailable')
        if student is None:
            _missing('Student', student_id)
        if student.is_blocked:
            raise PermissionError('Blocked students cannot apply')
        if job.company.is_blocked:
            raise PermissionError('Cannot apply to a blocked company')

        # eligibility chain — gpa, branch, graduation year
        if student.grade_avg < job.grade_floor:
            raise ValueError(
                f'Grade {student.grade_avg} below minimum {job.grade_floor}'
            )

        depts = [x.strip().lower() for x in job.valid_fields.split(',')]
        if student.study_field.lower() not in depts:
            raise ValueError(f'{student.study_field} not eligible')

        years = [y.strip() for y in job.valid_batches.split(',')]
        if str(student.batch_year) not in years:
            raise ValueError(f'Batch {student.batch_year} not eligible')

        # duplicate check — one application per drive per student
        if Application.query.filter(
            Application.student_id == student_id,
            Application.job_id == oid
        ).first():
            raise ValueError('Already applied')

        # already hired elsewhere — can't apply to new drives
        if Application.query.filter(
            Application.student_id == student_id,
            Application.stage == AppStatus.OFFER_ACCEPTED
        ).first():
            raise ValueError('Already hired elsewhere')

        app_rec = Application(
            student_id=student_id,
            job_id=oid,
            registered_on=datetime.now()
        )
        db.session.add(app_rec)
        db.session.commit()
        logger.info(f'student {student_id} applied to job {oid}')
        return {'message': 'Application submitted.'}

    def handle_offer(self, rid, student_id, decision):
        app_rec = Application.query.get(rid)
        student = Student.query.get(student_id)

        if student is None:
            _missing('Student', student_id)
        if app_rec is None:
            _missing('Application', rid)
        if app_rec.student_id != student_id:
            raise PermissionError('Unauthorized')
        if student.is_blocked:
            raise PermissionError('Blocked students cannot respond')
        if app_rec.stage != AppStatus.OFFER_ISSUED:
            raise ValueError('Only offers can be accepted/rejected')

        try:
            parsed = AppStatus(decision)
        except (ValueError, KeyError):
            raise ValueError('Invalid decision')

        if parsed not in [AppStatus.OFFER_ACCEPTED, AppStatus.OFFER_DECLINED]:
            raise ValueError('Must accept or decline')

        if parsed == AppStatus.OFFER_ACCEPTED:
            existing = Application.query.filter(
                Application.student_id == student_id,
                Application.stage == AppStatus.OFFER_ACCEPTED
            ).first()
            if existing:
                raise ValueError('Already accepted another offer')

            firm_id = app_rec.job.company_id
            hire_record = Hire(
                student_id=student_id,
                company_id=firm_id,
                job_id=app_rec.job_id,
                role_label=app_rec.job.role_label,
                compensation=app_rec.compensation,
                start_date=app_rec.start_date
            )
            db.session.add(hire_record)

            others = Application.query.filter(
                Application.student_id == student_id,
                Application.id != rid,
                Application.stage != AppStatus.OFFER_DECLINED
            ).all()
            for o in others:
                o.stage = AppStatus.REFUSED
                o.remarks = 'Auto-refused (accepted elsewhere)'

            job = app_rec.job
            job.slot_limit -= 1
            if job.slot_limit <= 0:
                job.phase = JobStatus.FROZEN
                remaining = Application.query.filter(
                    Application.job_id == job.id,
                    Application.id != rid,
                    Application.stage.notin_([
                        AppStatus.REFUSED,
                        AppStatus.OFFER_DECLINED,
                        AppStatus.OFFER_ACCEPTED
                    ])
                ).all()
                for r in remaining:
                    r.stage = AppStatus.REFUSED
                    r.remarks = 'Auto-refused (slots full)'

            fname = doc_svc.build_contract(hire_record)
            hire_record.agreement_doc = fname

        app_rec.stage = parsed
        db.session.commit()

        if parsed == AppStatus.OFFER_ACCEPTED:
            cache_delete(
                f'hires:company:{firm_id}',
                f'stats:company:{firm_id}',
                'stats:admin',
                'jobs:public',
                'jobs:admin'
            )
            logger.info(f'student {student_id} ACCEPTED offer from company {firm_id}')
        else:
            logger.info(f'student {student_id} DECLINED offer for application {rid}')

        return {'message': f'{parsed.value} recorded.'}

    # ── Hires ──────────────────────────────────────────────────────────

    def all_hires(self):
        rows = Hire.query.all()
        return {'hireData': [self._serialize(r) for r in rows]}

    def company_hires(self, company_id):
        key = f'hires:company:{company_id}'
        cached = cache_get(key)
        if cached is not None:
            return cached

        rows = Hire.query.filter_by(company_id=company_id).all()
        if not rows:
            raise LookupError('No hires found')

        data = {'hireData': [self._serialize(r) for r in rows]}
        cache_set(key, data, 1800)
        return data

    def hire_detail(self, company_id, hid):
        hire_record = Hire.query.get(hid)
        if hire_record is None:
            _missing('Hire', hid)
        if hire_record.company_id != company_id:
            raise PermissionError('Unauthorized')

        return {
            'id': hire_record.id,
            'candidate_name': hire_record.student.user.name,
            'candidate_email': hire_record.student.user.email,
            'candidate_id': hire_record.student_id,
            'vacancy_id': hire_record.job_id,
            'job_title': hire_record.role_label,
            'salary': hire_record.compensation,
            'joining_date': _iso(hire_record.start_date),
            'hired_at': _iso(hire_record.confirmed_on),
            'contract_file': hire_record.agreement_doc
        }

    def _serialize(self, r):
        return {
            'id': r.id,
            'candidate_name': r.student.user.name,
            'candidate_id': r.student_id,
            'employer_name': r.company.user.name,
            'job_title': r.role_label,
            'salary': r.compensation,
            'joining_date': _iso(r.start_date),
            'hired_at': _iso(r.confirmed_on),
            'contract_file': r.agreement_doc
        }
