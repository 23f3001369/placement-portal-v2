from flask_jwt_extended import create_access_token
from models import db, Identity, Seeker, Firm, IdentityRole, ReviewMark
from security import encode_password, verify_password
from cache import fetch_cached as cache_get, store_cached as cache_set, drop_cache as cache_delete
import os


def _missing(label, ident):
    raise LookupError(f'{label} #{ident} not found')


FIELD_MAP = {
    'contact_email': 'official_email',
    'about': 'overview',
    'industry': 'sector',
    'location': 'region',
    'website_link': 'web_address'
}


class AccountManager:

    # ── Registration ──────────────────────────────────────────────────────

    def signup_seeker(self, payload):
        person = Identity(
            name=payload['name'],
            email=payload['email'],
            category=IdentityRole.SEEKER
        )
        person.password_digest = encode_password(payload['password'])
        db.session.add(person)
        db.session.flush()

        record = Seeker(
            identity_id=person.id,
            grade_avg=float(payload['gpa']),
            study_field=payload['department'],
            batch_year=int(payload['grad_year'])
        )
        db.session.add(record)
        db.session.commit()
        cache_delete('seekers:overview', 'stats:admin')
        return 'Seeker account created.'

    def signup_sponsor(self, payload):
        person = Identity(
            name=payload['name'],
            email=payload['email'],
            category=IdentityRole.SPONSOR
        )
        person.password_digest = encode_password(payload['password'])
        db.session.add(person)
        db.session.flush()

        company = Firm(
            identity_id=person.id,
            official_email=payload['contact_email'],
            sector=payload['industry'],
            overview=payload['about']
        )
        db.session.add(company)
        db.session.commit()
        cache_delete('firms:admin', 'stats:admin')
        return 'Sponsor account created.'

    # ── Login ─────────────────────────────────────────────────────────────

    def login(self, payload):
        person = Identity.query.filter_by(email=payload['email']).first()
        if person is None:
            raise ValueError('Invalid email or password.')
        if not verify_password(person.password_digest, payload['password']):
            raise ValueError('Invalid email or password.')

        self._guard(person)

        token = create_access_token(
            identity=str(person.id),
            additional_claims={'role': person.category.value}
        )
        return {'access_token': token, 'role': person.category.value}

    def _guard(self, person):
        if person.category == IdentityRole.SEEKER:
            if person.seeker_ref.is_blocked:
                raise PermissionError('This account has been suspended.')
        elif person.category == IdentityRole.SPONSOR:
            company = person.sponsor_ref
            if company.is_blocked:
                raise PermissionError('This account has been suspended.')
            if company.review_flag == ReviewMark.UNCHECKED:
                raise PermissionError('Registration is pending review.')
            if company.review_flag == ReviewMark.DENIED:
                raise PermissionError('Contact administrator.')

    # ── Seeker ────────────────────────────────────────────────────────────

    def seeker_detail(self, uid):
        record = Seeker.query.get(uid)
        if record is None:
            _missing('Seeker', uid)

        placement = None
        if record.assignment:
            p = record.assignment
            placement = {
                'company_name': p.sponsor.identity.name,
                'job_title': p.role_label,
                'salary': p.compensation,
                'joining_date': p.start_date.isoformat() if p.start_date else None
            }

        return {
            'id': record.id,
            'name': record.identity.name,
            'email': record.identity.email,
            'gpa': record.grade_avg,
            'department': record.study_field,
            'grad_year': record.batch_year,
            'skills': record.skill_list,
            'resume_file': record.cv_document,
            'is_suspended': record.is_blocked,
            'hiring': placement
        }

    def seeker_roster(self):
        rows = Seeker.query.with_entities(
            Seeker.id,
            Identity.name.label('name'),
            Seeker.grade_avg,
            Seeker.study_field,
            Seeker.is_blocked
        ).join(Identity).all()

        data = {'candidateData': [{
            'id': r.id, 'name': r.name, 'gpa': r.grade_avg,
            'department': r.study_field, 'isSuspended': r.is_blocked
        } for r in rows]}

        if rows:
            cache_set('seekers:overview', data, 900)
        return data

    def seeker_block(self, uid, state):
        record = Seeker.query.get(uid)
        if record is None:
            _missing('Seeker', uid)
        record.is_blocked = state
        db.session.commit()
        cache_delete('seekers:overview', 'stats:admin')
        return {'id': record.id, 'is_suspended': record.is_blocked}

    def seeker_update(self, uid, updates, cv_file=None):
        record = Seeker.query.get(uid)
        if record is None:
            _missing('Seeker', uid)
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

    # ── Firm ──────────────────────────────────────────────────────────────

    def firm_roster(self, admin_only=False):
        key = 'firms:admin' if admin_only else 'firms:public'
        cached = cache_get(key)
        if cached is not None:
            return cached

        query = (
            Firm.query.all()
            if admin_only
            else Firm.query.filter_by(review_flag=ReviewMark.CLEARED, is_blocked=False).all()
        )

        data = {'employerData': [{
            'id': f.id, 'name': f.identity.name, 'industry': f.sector,
            'isApproved': f.review_flag.value, 'isSuspended': f.is_blocked
        } for f in query]}

        if query:
            cache_set(key, data, 600)
        return data

    def firm_detail(self, uid):
        company = Firm.query.get(uid)
        if company is None:
            _missing('Firm', uid)

        return {
            'id': company.id,
            'name': company.identity.name,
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
            } for v in company.opportunities]
        }

    def firm_approve(self, uid, flag):
        company = Firm.query.get(uid)
        if company is None:
            _missing('Firm', uid)
        try:
            parsed = ReviewMark(flag)
        except ValueError:
            raise ValueError('Invalid review flag')

        cache_delete('firms:admin', 'firms:public', 'stats:admin')

        if company.review_flag != ReviewMark.UNCHECKED:
            return {'id': company.id, 'approval_status': company.review_flag.value}

        company.review_flag = parsed
        db.session.commit()
        return {'id': company.id, 'approval_status': parsed.value}

    def firm_block(self, uid, state):
        company = Firm.query.get(uid)
        if company is None:
            _missing('Firm', uid)
        if company.review_flag != ReviewMark.CLEARED:
            raise ValueError('Cannot block an unapproved firm')
        company.is_blocked = state
        db.session.commit()
        cache_delete('firms:admin', 'firms:public', 'stats:admin')
        return {'id': company.id, 'is_suspended': state}

    def firm_update(self, uid, updates):
        company = Firm.query.get(uid)
        if company is None:
            _missing('Firm', uid)

        for req_key, model_attr in FIELD_MAP.items():
            if req_key in updates:
                setattr(company, model_attr, updates[req_key])

        if 'name' in updates:
            company.identity.name = updates['name']

        db.session.commit()
        return {'updated_data': updates}
