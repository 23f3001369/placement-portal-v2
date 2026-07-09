from models import (
    db, Opportunity, OpportunityPhase, Request, RequestStage,
    Firm, ReviewMark, Seeker, Confirmation
)
from datetime import datetime, date
from controllers.doc_ops import ReportFactory
from cache import fetch_cached as cache_get, store_cached as cache_set, drop_cache as cache_delete

doc_engine = ReportFactory()

VALID_NEXT = {
    RequestStage.REGISTERED: [RequestStage.SHORTLISTED, RequestStage.REFUSED],
    RequestStage.SHORTLISTED: [RequestStage.REFUSED, RequestStage.INTERVIEW_SET],
    RequestStage.INTERVIEW_SET: [RequestStage.OFFER_ISSUED, RequestStage.REFUSED],
}


def _missing(label, ident):
    raise LookupError(f'{label} #{ident} not found')


def _iso(d):
    return d.isoformat() if d else None


class PlacementOps:

    # ── Opportunity listing ───────────────────────────────────────────────

    def browse(self, seeker_view=False):
        key = 'postings:public' if seeker_view else 'postings:admin'
        cached = cache_get(key)
        if cached is not None:
            return cached

        if seeker_view:
            rows = Opportunity.query.filter_by(phase=OpportunityPhase.ACTIVE).join(
                Firm
            ).filter(Firm.is_blocked == False)
        else:
            rows = Opportunity.query.all()

        data = {'vacancyData': [{
            'id': o.id, 'title': o.role_label, 'status': o.phase.value,
            'employer': o.sponsor.identity.name,
            'deadline': o.deadline.isoformat(),
            'vacancies': o.slot_limit, 'required_skills': o.skill_req
        } for o in rows]}

        if rows:
            cache_set(key, data, 600)
        return data

    def detail(self, oid, as_sponsor=False, sponsor_id=None, as_seeker=False, seeker_id=None):
        posting = Opportunity.query.get(oid)
        if posting is None:
            _missing('Posting', oid)
        if as_sponsor and posting.sponsor.id != sponsor_id:
            raise PermissionError('Unauthorized')

        if as_seeker:
            app = Request.query.filter(
                Request.opportunity_id == oid,
                Request.seeker_id == seeker_id
            ).first()
            app_info = (
                {'id': app.id, 'status': app.stage.value}
                if app else 'NA'
            )
        else:
            app_info = [{
                'id': a.id, 'candidate_id': a.seeker_id,
                'candidate_name': a.participant.identity.name,
                'gpa': a.participant.grade_avg,
                'submitted_at': _iso(a.registered_on),
                'status': a.stage.value
            } for a in posting.requests]

        return {
            'id': posting.id,
            'employer_name': posting.sponsor.identity.name,
            'employer_id': posting.sponsor.id,
            'title': posting.role_label,
            'description': posting.description,
            'deadline': _iso(posting.deadline),
            'required_skills': posting.skill_req,
            'vacancies': posting.slot_limit,
            'min_gpa': posting.grade_floor,
            'eligible_branches': posting.valid_fields,
            'eligible_graduation_years': posting.valid_batches,
            'status': posting.phase.value,
            'created_at': _iso(posting.posted),
            'enrollments': app_info
        }

    def create(self, sponsor_id, payload):
        sponsor = Firm.query.get(sponsor_id)
        if sponsor.is_blocked:
            raise PermissionError('Suspended sponsors cannot post')
        if sponsor.review_flag != ReviewMark.CLEARED:
            raise PermissionError('Sponsor not cleared for posting')

        posting = Opportunity(
            firm_id=sponsor_id,
            role_label=payload['title'],
            description=payload['description'],
            deadline=datetime.fromisoformat(payload['deadline']),
            slot_limit=int(payload['vacancies']),
            skill_req=payload['required_skills'],
            grade_floor=float(payload['min_gpa']),
            valid_fields=payload['eligible_branches'],
            valid_batches=payload['eligible_graduation_years']
        )
        db.session.add(posting)
        db.session.commit()
        cache_delete('postings:admin')
        return 'Opportunity created. Pending admin review.'

    def review(self, oid, new_phase, is_admin=False):
        posting = Opportunity.query.get(oid)
        if posting is None:
            _missing('Posting', oid)
        try:
            parsed = OpportunityPhase(new_phase)
        except ValueError:
            raise ValueError('Invalid phase')

        allowed = [OpportunityPhase.ACTIVE, OpportunityPhase.DECLINED, OpportunityPhase.FROZEN]
        if parsed not in allowed:
            raise ValueError('Invalid phase transition')

        if is_admin and posting.phase == OpportunityPhase.PENDING_REVIEW and parsed in [
            OpportunityPhase.DECLINED, OpportunityPhase.ACTIVE
        ]:
            posting.phase = parsed
            db.session.commit()
            cache_delete('postings:public', 'postings:admin')
            return {'message': f'Posting status → {parsed.value}'}

        if not is_admin and posting.phase == OpportunityPhase.ACTIVE and parsed == OpportunityPhase.FROZEN:
            posting.phase = parsed
            db.session.commit()
            self._reject_rest(oid)
            cache_delete('postings:public', 'postings:admin')
            return {'message': 'Posting frozen'}

        raise ValueError('Invalid transition')

    def modify(self, sponsor_id, oid, payload):
        posting = Opportunity.query.get(oid)
        if posting is None:
            _missing('Posting', oid)
        if posting.firm_id != sponsor_id:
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
                setattr(posting, col, val)
                changed = True
        if changed:
            db.session.commit()
            cache_delete('postings:public', 'postings:admin')
            return 'Opportunity updated.'
        return 'Nothing to update.'

    def toggle(self, sponsor_id, oid, new_phase):
        posting = Opportunity.query.get(oid)
        if posting is None:
            _missing('Posting', oid)
        if posting.firm_id != sponsor_id:
            raise PermissionError('Unauthorized')
        try:
            parsed = OpportunityPhase(new_phase)
        except ValueError:
            raise ValueError('Invalid phase')
        if posting.phase == OpportunityPhase.FROZEN:
            raise ValueError('Cannot modify a frozen posting')
        if posting.phase != OpportunityPhase.ACTIVE:
            raise ValueError(
                f'Posting is {posting.phase.value}; only ACTIVE can be frozen'
            )

        if parsed == OpportunityPhase.FROZEN:
            posting.phase = parsed
            db.session.commit()
            count = self._reject_rest(oid)
            cache_delete('postings:public', 'postings:admin')
            return {
                'message': (
                    f'Posting frozen. {count} applications auto-refused.'
                )
            }
        raise ValueError('Only freeze is allowed')

    def _reject_rest(self, oid):
        pending = Request.query.filter_by(opportunity_id=oid).filter(
            Request.stage != RequestStage.OFFER_ACCEPTED
        ).all()
        count = 0
        for app in pending:
            if app.stage != RequestStage.REFUSED:
                app.stage = RequestStage.REFUSED
                app.remarks = 'Position closed'
                count += 1
        db.session.commit()
        return count

    # ── Request management ────────────────────────────────────────────────

    def query(self, as_seeker=False, seeker_id=None, as_sponsor=False, sponsor_id=None):
        if as_seeker:
            rows = Request.query.filter_by(seeker_id=seeker_id).all()
        elif as_sponsor:
            rows = Request.query.join(Opportunity).filter(
                Opportunity.firm_id == sponsor_id
            ).all()
        else:
            rows = Request.query.all()

        return {'enrollmentData': [{
            'id': r.id,
            'candidate_name': r.participant.identity.name,
            'employer_name': r.opening.sponsor.identity.name,
            'vacancy_id': r.opportunity_id,
            'job_title': r.opening.role_label,
            'submitted_at': _iso(r.registered_on),
            'status': r.stage.value
        } for r in rows]}

    def detail_one(self, rid, as_sponsor=False, sponsor_id=None, as_seeker=False, seeker_id=None):
        req = Request.query.get(rid)
        if req is None:
            _missing('Request', rid)
        if as_sponsor and req.opening.firm_id != sponsor_id:
            raise PermissionError('Sponsor access denied')
        if as_seeker and req.seeker_id != seeker_id:
            raise PermissionError('Seeker access denied')

        return {
            'id': req.id,
            'candidate_id': req.seeker_id,
            'candidate_name': req.participant.identity.name,
            'candidate_email': req.participant.identity.email,
            'gpa': req.participant.grade_avg,
            'department': req.participant.study_field,
            'skills': req.participant.skill_list,
            'resume_file': req.participant.cv_document,
            'vacancy_id': req.opportunity_id,
            'job_title': req.opening.role_label,
            'description': req.opening.description,
            'employer_name': req.opening.sponsor.identity.name,
            'employer_id': req.opening.sponsor.id,
            'submitted_at': _iso(req.registered_on),
            'status': req.stage.value,
            'interview_date': _iso(req.interview_at),
            'interview_location': req.meeting_venue,
            'salary': req.compensation,
            'joining_date': _iso(req.start_date),
            'feedback': req.remarks,
            'offer_file': req.offer_doc
        }

    def vacancy_apps(self, sponsor_id, oid):
        posting = Opportunity.query.get(oid)
        if posting is None:
            _missing('Posting', oid)
        if posting.firm_id != sponsor_id:
            raise PermissionError('Unauthorized')

        rows = Request.query.filter_by(opportunity_id=oid).all()
        return {'enrollmentData': [{
            'id': a.id, 'candidate_name': a.participant.identity.name,
            'candidate_id': a.seeker_id, 'gpa': a.participant.grade_avg,
            'department': a.participant.study_field,
            'submitted_at': _iso(a.registered_on),
            'status': a.stage.value
        } for a in rows]}

    def advance(self, sponsor_id, payload, rid):
        req = Request.query.get(rid)
        if req is None:
            _missing('Request', rid)
        if req.opening.firm_id != sponsor_id:
            raise PermissionError('Unauthorized')
        if req.opening.sponsor.is_blocked:
            raise PermissionError('Sponsor is blocked')
        if req.participant.is_blocked:
            raise PermissionError('Cannot update a blocked seeker')

        target = payload['status']
        try:
            target = RequestStage(target)
        except (ValueError, KeyError):
            raise ValueError('Invalid stage')

        if req.stage not in VALID_NEXT:
            raise ValueError(f'Cannot advance from {req.stage.value}')
        if target not in VALID_NEXT[req.stage]:
            raise ValueError(
                f'Invalid: {req.stage.value} → {target.value}'
            )

        if target == RequestStage.OFFER_ISSUED:
            salary = payload.get('salary')
            join_date = payload.get('joining_date')
            if not salary or not join_date:
                raise ValueError('Salary and joining date required')
            req.compensation = int(salary)
            req.start_date = date.fromisoformat(join_date)

        req.stage = target
        if payload.get('feedback') is not None:
            req.remarks = payload['feedback']

        if target == RequestStage.OFFER_ISSUED:
            fname = doc_engine.build_offer(req)
            req.offer_doc = fname

        db.session.commit()
        return {'message': f'Stage → {target.value}'}

    def schedule(self, sponsor_id, rid, payload):
        req = Request.query.get(rid)
        if req is None:
            _missing('Request', rid)
        if req.opening.firm_id != sponsor_id:
            raise PermissionError('Unauthorized')
        if req.opening.sponsor.is_blocked:
            raise PermissionError('Sponsor blocked')
        if req.participant.is_blocked:
            raise PermissionError('Seeker blocked')
        if req.stage != RequestStage.SHORTLISTED:
            raise ValueError('Only shortlisted requests can get interviews')

        req.interview_at = datetime.fromisoformat(payload['interview_date'])
        req.meeting_venue = payload['interview_location']
        req.stage = RequestStage.INTERVIEW_SET
        db.session.commit()
        return {'message': 'Interview scheduled'}

    def submit(self, oid, seeker_id):
        posting = Opportunity.query.get(oid)
        profile = Seeker.query.get(seeker_id)

        if posting is None or posting.phase != OpportunityPhase.ACTIVE:
            _missing('Posting', oid) if posting is None else None
            raise LookupError('Posting unavailable')
        if profile is None:
            _missing('Seeker', seeker_id)
        if profile.is_blocked:
            raise PermissionError('Blocked seekers cannot apply')
        if posting.sponsor.is_blocked:
            raise PermissionError('Cannot apply to a blocked sponsor')
        if profile.grade_avg < posting.grade_floor:
            raise ValueError(
                f'Grade {profile.grade_avg} below minimum {posting.grade_floor}'
            )

        depts = [x.strip().lower() for x in posting.valid_fields.split(',')]
        if profile.study_field.lower() not in depts:
            raise ValueError(f'{profile.study_field} not eligible')

        years = [y.strip() for y in posting.valid_batches.split(',')]
        if str(profile.batch_year) not in years:
            raise ValueError(f'Batch {profile.batch_year} not eligible')

        if Request.query.filter(
            Request.seeker_id == seeker_id,
            Request.opportunity_id == oid
        ).first():
            raise ValueError('Already applied')

        if Request.query.filter(
            Request.seeker_id == seeker_id,
            Request.stage == RequestStage.OFFER_ACCEPTED
        ).first():
            raise ValueError('Already hired elsewhere')

        req = Request(
            seeker_id=seeker_id,
            opportunity_id=oid,
            registered_on=datetime.now()
        )
        db.session.add(req)
        db.session.commit()
        return {'message': 'Application submitted.'}

    def respond_offer(self, rid, seeker_id, decision):
        req = Request.query.get(rid)
        profile = Seeker.query.get(seeker_id)

        if profile is None:
            _missing('Seeker', seeker_id)
        if req is None:
            _missing('Request', rid)
        if req.seeker_id != seeker_id:
            raise PermissionError('Unauthorized')
        if profile.is_blocked:
            raise PermissionError('Blocked seekers cannot respond')
        if req.stage != RequestStage.OFFER_ISSUED:
            raise ValueError('Only offers can be accepted/rejected')

        try:
            parsed = RequestStage(decision)
        except (ValueError, KeyError):
            raise ValueError('Invalid decision')

        if parsed not in [RequestStage.OFFER_ACCEPTED, RequestStage.OFFER_DECLINED]:
            raise ValueError('Must accept or decline')

        if parsed == RequestStage.OFFER_ACCEPTED:
            existing = Request.query.filter(
                Request.seeker_id == seeker_id,
                Request.stage == RequestStage.OFFER_ACCEPTED
            ).first()
            if existing:
                raise ValueError('Already accepted another offer')

            firm_id = req.opening.firm_id
            record = Confirmation(
                seeker_id=seeker_id,
                sponsor_id=firm_id,
                opportunity_id=req.opportunity_id,
                role_label=req.opening.role_label,
                compensation=req.compensation,
                start_date=req.start_date
            )
            db.session.add(record)

            others = Request.query.filter(
                Request.seeker_id == seeker_id,
                Request.id != rid,
                Request.stage != RequestStage.OFFER_DECLINED
            ).all()
            for o in others:
                o.stage = RequestStage.REFUSED
                o.remarks = 'Auto-refused (accepted elsewhere)'

            posting = req.opening
            posting.slot_limit -= 1
            if posting.slot_limit <= 0:
                posting.phase = OpportunityPhase.FROZEN
                remaining = Request.query.filter(
                    Request.opportunity_id == posting.id,
                    Request.id != rid,
                    Request.stage.notin_([
                        RequestStage.REFUSED,
                        RequestStage.OFFER_DECLINED,
                        RequestStage.OFFER_ACCEPTED
                    ])
                ).all()
                for r in remaining:
                    r.stage = RequestStage.REFUSED
                    r.remarks = 'Auto-refused (slots full)'

            fname = doc_engine.build_contract(record)
            record.agreement_doc = fname

        req.stage = parsed
        db.session.commit()

        if parsed == RequestStage.OFFER_ACCEPTED:
            cache_delete(
                f'hirings:sponsor:{firm_id}',
                f'stats:sponsor:{firm_id}',
                'stats:admin',
                'postings:public',
                'postings:admin'
            )

        return {'message': f'{parsed.value} recorded.'}

    # ── Hirings ───────────────────────────────────────────────────────────

    def all_hirings(self):
        rows = Confirmation.query.all()
        return {'hiringData': [self._serialize(r) for r in rows]}

    def sponsor_hirings(self, sponsor_id):
        key = f'hirings:sponsor:{sponsor_id}'
        cached = cache_get(key)
        if cached is not None:
            return cached

        rows = Confirmation.query.filter_by(sponsor_id=sponsor_id).all()
        if not rows:
            raise LookupError('No hirings found')

        data = {'hiringData': [self._serialize(r) for r in rows]}
        cache_set(key, data, 1800)
        return data

    def hiring_detail(self, sponsor_id, hid):
        record = Confirmation.query.get(hid)
        if record is None:
            _missing('Confirmation', hid)
        if record.sponsor_id != sponsor_id:
            raise PermissionError('Unauthorized')

        return {
            'id': record.id,
            'candidate_name': record.participant.identity.name,
            'candidate_email': record.participant.identity.email,
            'candidate_id': record.seeker_id,
            'vacancy_id': record.opportunity_id,
            'job_title': record.role_label,
            'salary': record.compensation,
            'joining_date': _iso(record.start_date),
            'hired_at': _iso(record.confirmed_on),
            'contract_file': record.agreement_doc
        }

    def _serialize(self, r):
        return {
            'id': r.id,
            'candidate_name': r.participant.identity.name,
            'candidate_id': r.seeker_id,
            'employer_name': r.sponsor.identity.name,
            'job_title': r.role_label,
            'salary': r.compensation,
            'joining_date': _iso(r.start_date),
            'hired_at': _iso(r.confirmed_on),
            'contract_file': r.agreement_doc
        }
