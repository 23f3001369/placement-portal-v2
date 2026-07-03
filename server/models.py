from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import enum
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class AccountRole(enum.Enum):
    ADMIN = 'admin'
    CANDIDATE = 'candidate'
    EMPLOYER = 'employer'

class Account(db.Model):
    __tablename__ = 'account'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), unique=False, nullable=False)
    email = db.Column(db.String(30), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.Enum(AccountRole), nullable=False, default=AccountRole.CANDIDATE)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    candidate = db.relationship('Candidate', back_populates='account', uselist=False)
    employer = db.relationship('Employer', back_populates='account', uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Candidate(db.Model):
    __tablename__ = 'candidate'
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False, unique=True)
    gpa = db.Column(db.Float, nullable=False)
    department = db.Column(db.String(20), nullable=False)
    grad_year = db.Column(db.Integer, nullable=False)
    skills = db.Column(db.String(300))
    resume_file = db.Column(db.String(100))
    is_suspended = db.Column(db.Boolean, nullable=False, default=False)

    account = db.relationship('Account', back_populates='candidate')
    enrollments = db.relationship('Enrollment', back_populates='candidate')
    hiring = db.relationship('HiringRecord', back_populates='candidate', uselist=False)


class ApprovalStatus(enum.Enum):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'

class Employer(db.Model):
    __tablename__ = 'employer'
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False, unique=True)
    is_approved = db.Column(db.Enum(ApprovalStatus), nullable=False, default=ApprovalStatus.PENDING)
    contact_email = db.Column(db.String(30), unique=False, nullable=False)
    about = db.Column(db.Text, nullable=False)
    industry = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(50))
    website_link = db.Column(db.String(30))
    is_suspended = db.Column(db.Boolean, nullable=False, default=False)

    account = db.relationship('Account', back_populates='employer')
    vacancies = db.relationship('Vacancy', back_populates='employer')
    hiring_records = db.relationship('HiringRecord', back_populates='employer')


class VacancyStatus(enum.Enum):
    OPEN = 'open'
    CLOSED = 'closed'
    PENDING = 'pending'
    REJECTED = 'rejected'
    
class Vacancy(db.Model):
    __tablename__ = 'vacancy'
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('employer.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    deadline = db.Column(db.DateTime, nullable=False)
    required_skills = db.Column(db.String(300), nullable=False)
    openings_count = db.Column(db.Integer, default=1, nullable=False)
    status = db.Column(db.Enum(VacancyStatus), nullable=False, default=VacancyStatus.PENDING)
    min_gpa = db.Column(db.Float, nullable=False)
    allowed_departments = db.Column(db.String(200), nullable=False)
    allowed_grad_years = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employer = db.relationship('Employer', back_populates='vacancies')
    enrollments = db.relationship('Enrollment', back_populates='vacancy')
    hiring_records = db.relationship('HiringRecord', back_populates='vacancy')


class EnrollmentStatus(enum.Enum):
    APPLIED = 'applied'
    SHORTLISTED = 'shortlisted'
    INTERVIEW_SCHEDULED = 'interview_scheduled'
    REJECTED = 'rejected'
    OFFER_RELEASED = 'offer_released'
    OFFER_ACCEPTED = 'offer_accepted'
    OFFER_REJECTED = 'offer_rejected'

class Enrollment(db.Model):
    __tablename__ = 'enrollment'
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    vacancy_id = db.Column(db.Integer, db.ForeignKey('vacancy.id'), nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum(EnrollmentStatus), nullable=False, default=EnrollmentStatus.APPLIED)
    interview_date = db.Column(db.DateTime)
    interview_location = db.Column(db.String(100))
    salary = db.Column(db.Integer)
    joining_date = db.Column(db.Date)
    feedback = db.Column(db.Text)
    offer_file = db.Column(db.String(100))

    candidate = db.relationship('Candidate', back_populates='enrollments')
    vacancy = db.relationship('Vacancy', back_populates='enrollments')

    __table_args__ = (db.UniqueConstraint('candidate_id', 'vacancy_id', name='unique_candidate_vacancy'),)


class HiringRecord(db.Model):
    __tablename__ = 'hiring_record'
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False, unique=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('employer.id'), nullable=False)
    vacancy_id = db.Column(db.Integer, db.ForeignKey('vacancy.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.Integer, nullable=False)
    joining_date = db.Column(db.Date, nullable=False)
    hired_at = db.Column(db.DateTime, default=datetime.utcnow)
    contract_file = db.Column(db.String(100))

    candidate = db.relationship('Candidate', back_populates='hiring')
    employer = db.relationship('Employer', back_populates='hiring_records')
    vacancy = db.relationship('Vacancy', back_populates='hiring_records')
