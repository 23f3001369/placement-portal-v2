import logging
from flask import Flask, jsonify
from config import settings
from models import db, User, UserRole
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from endpoints.access_routes import auth_bp
from endpoints.resource_routes import student_bp, company_bp, admin_bp
from celery import Celery, Task
from celery.schedules import crontab
from mail import mail
from cache import redis_store as redis
from security import encode_password

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger('portal')


def build_portal():
    app = Flask(__name__)

    # -- load configuration from our settings module
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = settings.JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = settings.JWT_ACCESS_TOKEN_EXPIRES
    app.secret_key = settings.SECRET_KEY

    # email configuration for Celery tasks to send notifications
    app.config['MAIL_SERVER'] = settings.MAIL_SERVER
    app.config['MAIL_PORT'] = settings.MAIL_PORT
    app.config['MAIL_USE_TLS'] = settings.MAIL_USE_TLS
    app.config['MAIL_USE_SSL'] = settings.MAIL_USE_SSL
    app.config['MAIL_USERNAME'] = settings.MAIL_USERNAME
    app.config['MAIL_PASSWORD'] = settings.MAIL_PASSWORD
    app.config['MAIL_DEFAULT_SENDER'] = settings.MAIL_DEFAULT_SENDER
    app.config['REDIS_URL'] = settings.REDIS_CACHE_URL

    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app, origins=[settings.FRONTEND_URL])
    mail.init_app(app)
    redis.init_app(app)

    # register all route blueprints — order matters for url-rule precedence
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(admin_bp)

    return app, jwt


def wire_celery(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object({
        'broker_url': settings.BROKER_URL,
        'result_backend': settings.RESULT_BACKEND,
        'task_ignore_result': False,
        'timezone': 'Asia/Kolkata',
        'enable_utc': True,
        'beat_schedule': {
            'deadline-reminder-morning': {
                'task': 'task_deadline_reminder',
                'schedule': crontab(hour=9, minute=0)
            },
            'deadline-reminder-evening': {
                'task': 'task_deadline_reminder',
                'schedule': crontab(hour=18, minute=0),
            },
            'interview-reminder-morning': {
                'task': 'task_remind_interviews',
                'schedule': crontab(hour=8, minute=0)
            },
            'interview-reminder-evening': {
                'task': 'task_remind_interviews',
                'schedule': crontab(hour=20, minute=0),
            },
            'monthly-report-generation': {
                'task': 'task_monthly_placement_report',
                'schedule': crontab(hour=7, minute=0, day_of_month=1),
            },
        },
    })
    celery_app.set_default()
    app.extensions['celery'] = celery_app
    return celery_app


app, jwt = build_portal()
celery = wire_celery(app)


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    logger.warning(f'token expired for identity {jwt_payload.get("sub", "?")}')
    return {'error': 'token_expired'}, 401


def bootstrap_admin():
    # pre-seed the institute admin account — this runs once when db is created
    root = User.query.filter_by(category=UserRole.ADMIN).first()
    if root is None:
        root = User(name='Admin', email='admin@mail.com', category=UserRole.ADMIN)
        root.password_digest = encode_password('Admin123')
        db.session.add(root)
        db.session.commit()
        logger.info('admin account created (admin@mail.com / Admin123)')


@app.before_request
def ensure_admin_exists():
    # lazy-guarantee the admin is always present before any request is processed
    # this is simpler than managing separate seed scripts across environments
    try:
        if User.query.filter_by(category=UserRole.ADMIN).count() == 0:
            bootstrap_admin()
    except Exception:
        # database might not be created yet (first run), ignore
        pass


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        bootstrap_admin()

    logger.info('starting placement portal on http://127.0.0.1:5000')
    app.run(debug=True)
