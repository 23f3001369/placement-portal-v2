from flask_jwt_extended import create_access_token
from models import db, Account, Candidate, Employer, AccountRole, ApprovalStatus
from cache import cache_delete


class AuthService:
    def register_candidate(self, data):
        try:
            account = Account(
                name=data['name'],
                email=data['email'],
                role=AccountRole.CANDIDATE
            )
            account.set_password(data['password'])
            db.session.add(account)
            db.session.flush()

            candidate = Candidate(
                account_id=account.id,
                gpa=data['gpa'],
                department=data['department'],
                grad_year=data['grad_year']
            )
            db.session.add(candidate)
            db.session.commit()
            cache_delete('candidates:list')
            return 'Candidate registered successfully.'

        except Exception:
            db.session.rollback()
            raise

    def register_employer(self, data):
        try:
            account = Account(
                name=data['name'],
                email=data['email'],
                role=AccountRole.EMPLOYER
            )
            account.set_password(data['password'])
            db.session.add(account)
            db.session.flush()

            employer = Employer(
                account_id=account.id,
                contact_email=data['contact_email'],
                industry=data['industry'],
                about=data['about']
            )
            db.session.add(employer)
            db.session.commit()
            cache_delete('employers:admin')
            return 'Employer registered successfully.'

        except Exception:
            db.session.rollback()
            raise

    def login(self, data):
        account = Account.query.filter_by(email=data['email']).first()
        if not account or not account.check_password(data['password']):
            raise ValueError('Email or Password Incorrect')

        if account.role == AccountRole.CANDIDATE and account.candidate.is_suspended:
            raise PermissionError('Candidate is suspended.')

        if account.role == AccountRole.EMPLOYER:
            if account.employer.is_suspended:
                raise PermissionError('Employer is suspended')
            if account.employer.is_approved == ApprovalStatus.PENDING:
                raise PermissionError('Employer is not approved yet')
            if account.employer.is_approved == ApprovalStatus.REJECTED:
                raise PermissionError('Employer registration is rejected')

        additional_claims = {'role': account.role.value}
        access_token = create_access_token(
            identity=str(account.id),
            additional_claims=additional_claims
        )

        return {'access_token': access_token, 'role': account.role.value}
