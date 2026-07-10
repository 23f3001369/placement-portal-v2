import logging
from flask_jwt_extended import create_access_token
from models import db, User, Student, Company, UserRole, ReviewStatus
from security import encode_password, verify_password
from cache import fetch_cached as cache_get, store_cached as cache_set, drop_cache as cache_delete
import os

logger = logging.getLogger('portal')


def _missing(label, ident):
    raise LookupError(f'{label} #{ident} not found')


# maps incoming json field names to actual model column names
# kept this way because the frontend sends snake_case but the db
# schema uses different naming (legacy migration artifact)
FIELD_MAP = {
    'about': 'overview',
    'industry': 'sector',
    'location': 'region',
    'website_link': 'web_address'
}


class UserService:

    def signup_student(self, payload):
        pwd = payload.get('password', '')
        if len(pwd) < 6:
            raise ValueError('Password must be at least 6 characters')
        person = User(
            name=payload['name'],
            email=payload['email'],
            category=UserRole.STUDENT
        )
        person.password_digest = encode_password(pwd)
        db.session.add(person)
        db.session.flush()

        record = Student(
            user_id=person.id,
            grade_avg=float(payload['gpa']),
            study_field=payload['department'],
            batch_year=int(payload['grad_year'])
        )
        db.session.add(record)
        db.session.commit()

        # invalidate caches so admin dashboard reflects new count
        cache_delete('students:overview', 'stats:admin')
        logger.info(f'student registered: {payload["email"]}')
        return 'Student account created.'


    def signup_company(self, payload):
        pwd = payload.get('password', '')
        if len(pwd) < 6:
            raise ValueError('Password must be at least 6 characters')
        person = User(
            name=payload['name'],
            email=payload['email'],
            category=UserRole.COMPANY
        )
        person.password_digest = encode_password(pwd)
        db.session.add(person)
        db.session.flush()

        company = Company(
            user_id=person.id,
            official_email=payload['contact_email'],
            sector=payload['industry'],
            overview=payload['about']
        )
        db.session.add(company)
        db.session.commit()
        cache_delete('companies:admin', 'stats:admin')
        logger.info(f"company registered: {payload['email']} (pending approval)")
        return 'Company account created.'

    def login(self, payload):
        person = User.query.filter_by(email=payload['email']).first()
        if person is None:
            raise ValueError('Invalid email or password.')
        if not verify_password(person.password_digest, payload['password']):
            raise ValueError('Invalid email or password.')

        self._guard(person)

        token = create_access_token(
            identity=str(person.id),
            additional_claims={'role': person.category.value}
        )
        logger.info(f"login: {payload['email']} ({person.category.value})")
        return {'access_token': token, 'role': person.category.value}

    def _guard(self, person):
        # pre-login checks — handles suspended accounts and pending reviews
        if person.category == UserRole.STUDENT:
            ref = person.student_profile
            if ref is None:
                raise PermissionError('Profile not found.')
            if ref.is_blocked:
                raise PermissionError('This account has been suspended.')
        elif person.category == UserRole.COMPANY:
            c = person.company_profile
            if c is None:
                raise PermissionError('Profile not found.')
            if c.is_blocked:
                raise PermissionError('This account has been suspended.')
            if c.review_flag == ReviewStatus.UNCHECKED:
                raise PermissionError('Registration is pending review.')
            if c.review_flag == ReviewStatus.DENIED:
                raise PermissionError('Contact administrator.')

    def student_detail(self, uid):
        record = Student.query.get(uid)
        if record is None:
            _missing('Student', uid)

        placement = None
        if record.hire:
            p = record.hire
            placement = {
                'employer_name': p.company.user.name,
                'job_title': p.role_label,
                'salary': p.compensation,
                'joining_date': p.start_date.isoformat() if p.start_date else None
            }

        return {
            'id': record.id,
            'name': record.user.name,
            'email': record.user.email,
            'gpa': record.grade_avg,
            'department': record.study_field,
            'grad_year': record.batch_year,
            'skills': record.skill_list,
            'resume_file': record.cv_document,
            'is_suspended': record.is_blocked,
            'hiring': placement
        }

    def student_roster(self):
        rows = Student.query.with_entities(
            Student.id,
            User.name.label('name'),
            Student.grade_avg,
            Student.study_field,
            Student.is_blocked
        ).join(User).all()

        data = {'studentData': [{
            'id': r.id, 'name': r.name, 'gpa': r.grade_avg,
            'department': r.study_field, 'isSuspended': r.is_blocked
        } for r in rows]}

        if rows:
            cache_set('students:overview', data, 900)
        return data

    def student_block(self, uid, state):
        record = Student.query.get(uid)
        if record is None:
            _missing('Student', uid)
        record.is_blocked = state
        db.session.commit()
        cache_delete('students:overview', 'stats:admin')
        verb = 'suspended' if state else 'restored'
        logger.info(f'student {uid} {verb}')
        return {'id': record.id, 'is_suspended': record.is_blocked}

    def student_update(self, uid, updates, cv_file=None):
        record = Student.query.get(uid)
        if record is None:
            _missing('Student', uid)
        if record.is_blocked:
            raise RuntimeError('Cannot modify a blocked account')

        if 'skills' in updates:
            record.skill_list = updates['skills']
        if 'gpa' in updates:
            record.grade_avg = float(updates['gpa'])
        if cv_file:
            target = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'static', 'resume'
            )
            os.makedirs(target, exist_ok=True)
            name = f'cv_{uid}.pdf'
            cv_file.save(os.path.join(target, name))
            record.cv_document = name

        db.session.commit()
        return {'updated_data': updates}


    def company_roster(self, admin_only=False):
        key = 'companies:admin' if admin_only else 'companies:public'
        cached = cache_get(key)
        if cached is not None:
            return cached

        query = (
            Company.query.all()
            if admin_only
            else Company.query.filter_by(review_flag=ReviewStatus.CLEARED, is_blocked=False).all()
        )

        data = {'companyData': [{
            'id': f.id, 'name': f.user.name, 'industry': f.sector,
            'isApproved': f.review_flag.value, 'isSuspended': f.is_blocked
        } for f in query]}

        if query:
            cache_set(key, data, 600)
        return data

    def company_detail(self, uid):
        company = Company.query.get(uid)
        if company is None:
            _missing('Company', uid)

        return {
            'id': company.id,
            'name': company.user.name,
            'contact_email': company.official_email,
            'about': company.overview,
            'industry': company.sector,
            'location': company.region,
            'website_link': company.web_address,
            'is_approved': company.review_flag.value,
            'is_suspended': company.is_blocked,
            'jobs': [{
                'id': v.id, 'title': v.role_label,
                'status': v.phase.value, 'deadline': v.deadline.isoformat(),
                'vacancies': v.slot_limit
            } for v in company.jobs]
        }

    def company_approve(self, uid, flag):
        company = Company.query.get(uid)
        if company is None:
            _missing('Company', uid)
        try:
            parsed = ReviewStatus(flag)
        except ValueError:
            raise ValueError('Invalid review flag')

        cache_delete('companies:admin', 'companies:public', 'stats:admin')

        if company.review_flag != ReviewStatus.UNCHECKED:
            logger.warning(f'company {uid} already processed (status={company.review_flag.value})')
            return {'id': company.id, 'approval_status': company.review_flag.value}

        company.review_flag = parsed
        db.session.commit()
        logger.info(f'company {uid} review set to {parsed.value}')
        return {'id': company.id, 'approval_status': parsed.value}

    def company_block(self, uid, state):
        company = Company.query.get(uid)
        if company is None:
            _missing('Company', uid)
        if company.review_flag != ReviewStatus.CLEARED:
            raise ValueError('Cannot block an unapproved firm')
        company.is_blocked = state
        db.session.commit()
        cache_delete('companies:admin', 'companies:public', 'stats:admin')
        verb = 'blocked' if state else 'unblocked'
        logger.info(f'company {uid} {verb}')
        return {'id': company.id, 'is_suspended': state}

    def company_update(self, uid, updates):
        company = Company.query.get(uid)
        if company is None:
            _missing('Company', uid)

        for req_key, model_attr in FIELD_MAP.items():
            if req_key in updates:
                setattr(company, model_attr, updates[req_key])

        db.session.commit()
        return {'updated_data': updates}
