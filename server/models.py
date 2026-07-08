from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import enum

db = SQLAlchemy()


class IdentityRole(enum.Enum):
    ROOT = 'root'
    SEEKER = 'seeker'
    SPONSOR = 'sponsor'


class ReviewMark(enum.Enum):
    UNCHECKED = 'unchecked'
    CLEARED = 'cleared'
    DENIED = 'denied'


class OpportunityPhase(enum.Enum):
    PENDING_REVIEW = 'pending_review'
    ACTIVE = 'active'
    FROZEN = 'frozen'
    DECLINED = 'declined'


class RequestStage(enum.Enum):
    REGISTERED = 'registered'
    SHORTLISTED = 'shortlisted'
    INTERVIEW_SET = 'interview_set'
    REFUSED = 'refused'
    OFFER_ISSUED = 'offer_issued'
    OFFER_ACCEPTED = 'offer_accepted'
    OFFER_DECLINED = 'offer_declined'


class Firm(db.Model):
    __tablename__ = 'firms'

    id = db.Column(db.Integer, primary_key=True)
    identity_id = db.Column(db.Integer, db.ForeignKey('identities.id'), nullable=False, unique=True)
    review_flag = db.Column('review_flag', db.Enum(ReviewMark), nullable=False, default=ReviewMark.UNCHECKED)
    official_email = db.Column('official_email', db.String(30), nullable=False)
    overview = db.Column('overview', db.Text, nullable=False)
    sector = db.Column('sector', db.String(50), nullable=False)
    region = db.Column('region', db.String(50))
    web_address = db.Column('web_address', db.String(30))
    is_blocked = db.Column('is_blocked', db.Boolean, nullable=False, default=False)
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    opportunities = db.relationship('Opportunity', backref='sponsor', lazy='dynamic')
    assignments = db.relationship('Confirmation', backref='sponsor', lazy='select')


class Seeker(db.Model):
    __tablename__ = 'seekers'

    id = db.Column(db.Integer, primary_key=True)
    identity_id = db.Column(db.Integer, db.ForeignKey('identities.id'), nullable=False, unique=True)
    grade_avg = db.Column('grade_avg', db.Float, nullable=False)
    study_field = db.Column('study_field', db.String(20), nullable=False)
    batch_year = db.Column('batch_year', db.Integer, nullable=False)
    skill_list = db.Column('skill_list', db.String(300))
    cv_document = db.Column('cv_document', db.String(100))
    is_blocked = db.Column('is_blocked', db.Boolean, nullable=False, default=False)
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    requests = db.relationship('Request', backref='participant', lazy='dynamic')
    assignment = db.relationship('Confirmation', backref='participant', uselist=False, lazy='joined')


class Identity(db.Model):
    __tablename__ = 'identities'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(30), unique=True, nullable=False)
    password_digest = db.Column('password_digest', db.String(256), nullable=False)
    category = db.Column(db.Enum(IdentityRole), nullable=False, default=IdentityRole.SEEKER)
    created = db.Column('created', db.DateTime, default=datetime.utcnow)

    seeker_ref = db.relationship('Seeker', backref='identity', uselist=False, lazy='joined')
    sponsor_ref = db.relationship('Firm', backref='identity', uselist=False, lazy='joined')


class Opportunity(db.Model):
    __tablename__ = 'opportunities'

    id = db.Column(db.Integer, primary_key=True)
    firm_id = db.Column(db.Integer, db.ForeignKey('firms.id'), nullable=False)
    role_label = db.Column('role_label', db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    deadline = db.Column(db.DateTime, nullable=False)
    skill_req = db.Column('skill_req', db.String(300), nullable=False)
    slot_limit = db.Column('slot_limit', db.Integer, default=1, nullable=False)
    phase = db.Column('phase', db.Enum(OpportunityPhase), nullable=False, default=OpportunityPhase.PENDING_REVIEW)
    grade_floor = db.Column('grade_floor', db.Float, nullable=False)
    valid_fields = db.Column('valid_fields', db.String(200), nullable=False)
    valid_batches = db.Column('valid_batches', db.String(100), nullable=False)
    posted = db.Column('posted', db.DateTime, default=datetime.utcnow)
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    requests = db.relationship('Request', backref='opening', lazy='dynamic')
    assignments = db.relationship('Confirmation', backref='opening', lazy='select')


class Request(db.Model):
    __tablename__ = 'requests'

    id = db.Column(db.Integer, primary_key=True)
    seeker_id = db.Column(db.Integer, db.ForeignKey('seekers.id'), nullable=False)
    opportunity_id = db.Column(db.Integer, db.ForeignKey('opportunities.id'), nullable=False)
    registered_on = db.Column('registered_on', db.DateTime, default=datetime.utcnow)
    stage = db.Column('stage', db.Enum(RequestStage), nullable=False, default=RequestStage.REGISTERED)
    interview_at = db.Column('interview_at', db.DateTime)
    meeting_venue = db.Column('meeting_venue', db.String(100))
    compensation = db.Column('compensation', db.Integer)
    start_date = db.Column('start_date', db.Date)
    remarks = db.Column('remarks', db.Text)
    offer_doc = db.Column('offer_doc', db.String(100))
    schema_ver = db.Column('schema_ver', db.Integer, default=2)

    __table_args__ = (db.UniqueConstraint('seeker_id', 'opportunity_id', name='unique_participant_opening'),)


class Confirmation(db.Model):
    __tablename__ = 'confirmations'

    id = db.Column(db.Integer, primary_key=True)
    seeker_id = db.Column(db.Integer, db.ForeignKey('seekers.id'), nullable=False, unique=True)
    sponsor_id = db.Column(db.Integer, db.ForeignKey('firms.id'), nullable=False)
    opportunity_id = db.Column(db.Integer, db.ForeignKey('opportunities.id'), nullable=False)
    role_label = db.Column('role_label', db.String(100), nullable=False)
    compensation = db.Column('compensation', db.Integer, nullable=False)
    start_date = db.Column('start_date', db.Date, nullable=False)
    confirmed_on = db.Column('confirmed_on', db.DateTime, default=datetime.utcnow)
    agreement_doc = db.Column('agreement_doc', db.String(100))
    schema_ver = db.Column('schema_ver', db.Integer, default=2)
