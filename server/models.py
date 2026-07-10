from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import enum

db = SQLAlchemy()

# Role & status enums

class UserRole(enum.Enum):
    ADMIN = 'admin'
    STUDENT = 'student'
    COMPANY = 'company'


class ReviewStatus(enum.Enum):
    UNCHECKED = 'unchecked'   # pending admin review
    CLEARED = 'cleared'       # approved
    DENIED = 'denied'


class JobStatus(enum.Enum):
    PENDING_REVIEW = 'pending_review'
    ACTIVE = 'active'
    FROZEN = 'frozen'
    DECLINED = 'declined'


class AppStatus(enum.Enum):
    APPLIED = 'applied'
    SHORTLISTED = 'shortlisted'
    INTERVIEW_SET = 'interview_set'
    REFUSED = 'refused'
    OFFER_ISSUED = 'offer_issued'
    OFFER_ACCEPTED = 'offer_accepted'
    OFFER_DECLINED = 'offer_declined'

#── Models ──────────────────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(30), unique=True, nullable=False)
    password_digest = db.Column('password_digest', db.String(256), nullable=False)
    category = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.STUDENT)
    created = db.Column('created', db.DateTime, default=datetime.utcnow)

    student_profile = db.relationship('Student', backref='user', uselist=False, lazy='joined')
    company_profile = db.relationship('Company', backref='user', uselist=False, lazy='joined')


class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    grade_avg = db.Column('grade_avg', db.Float, nullable=False)
    study_field = db.Column('study_field', db.String(20), nullable=False)
    batch_year = db.Column('batch_year', db.Integer, nullable=False)
    skill_list = db.Column('skill_list', db.String(300))
    cv_document = db.Column('cv_document', db.String(100))
    is_blocked = db.Column('is_blocked', db.Boolean, nullable=False, default=False)
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    applications = db.relationship('Application', backref='student', lazy='dynamic')
    # a student can have at most one active hiring record
    hire = db.relationship('Hire', backref='student', uselist=False, lazy='joined')


class Company(db.Model):
    __tablename__ = 'companies'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    review_flag = db.Column('review_flag', db.Enum(ReviewStatus), nullable=False, default=ReviewStatus.UNCHECKED)
    official_email = db.Column('official_email', db.String(30), nullable=False)
    overview = db.Column('overview', db.Text, nullable=False)
    sector = db.Column('sector', db.String(50), nullable=False)
    region = db.Column('region', db.String(50))
    web_address = db.Column('web_address', db.String(30))
    is_blocked = db.Column('is_blocked', db.Boolean, nullable=False, default=False)
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    jobs = db.relationship('Job', backref='company', lazy='dynamic')
    hires = db.relationship('Hire', backref='company', lazy='select')


class Job(db.Model):
    __tablename__ = 'jobs'

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    role_label = db.Column('role_label', db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    deadline = db.Column(db.DateTime, nullable=False)
    skill_req = db.Column('skill_req', db.String(300), nullable=False)
    slot_limit = db.Column('slot_limit', db.Integer, default=1, nullable=False)
    phase = db.Column('phase', db.Enum(JobStatus), nullable=False, default=JobStatus.PENDING_REVIEW)
    grade_floor = db.Column('grade_floor', db.Float, nullable=False)
    valid_fields = db.Column('valid_fields', db.String(200), nullable=False)
    valid_batches = db.Column('valid_batches', db.String(100), nullable=False)
    posted = db.Column('posted', db.DateTime, default=datetime.utcnow)
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    applications = db.relationship('Application', backref='job', lazy='dynamic')
    hires = db.relationship('Hire', backref='job', lazy='select')


class Application(db.Model):
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    registered_on = db.Column('registered_on', db.DateTime, default=datetime.utcnow)
    stage = db.Column('stage', db.Enum(AppStatus), nullable=False, default=AppStatus.APPLIED)
    interview_at = db.Column('interview_at', db.DateTime)
    meeting_venue = db.Column('meeting_venue', db.String(100))
    compensation = db.Column('compensation', db.Integer)
    start_date = db.Column('start_date', db.Date)
    remarks = db.Column('remarks', db.Text)
    offer_doc = db.Column('offer_doc', db.String(100))
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    # prevents one student from applying to same job twice
    __table_args__ = (db.UniqueConstraint('student_id', 'job_id', name='unique_student_job'),)


class Hire(db.Model):
    __tablename__ = 'hires'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, unique=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    role_label = db.Column('role_label', db.String(100), nullable=False)
    compensation = db.Column('compensation', db.Integer, nullable=False)
    start_date = db.Column('start_date', db.Date, nullable=False)
    confirmed_on = db.Column('confirmed_on', db.DateTime, default=datetime.utcnow)
    agreement_doc = db.Column('agreement_doc', db.String(100))
    schema_ver = db.Column('schema_ver', db.Integer, default=2)
