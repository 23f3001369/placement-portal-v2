from flask import Flask
from config import settings
from models import db, Identity, IdentityRole
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from endpoints.access_routes import auth_bp
from endpoints.resource_routes import seeker_bp, sponsor_bp, root_bp
from celery import Celery, Task
from celery.schedules import crontab
from mail import mail
from cache import redis_store as redis
from security import encode_password


def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = settings.JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = settings.JWT_ACCESS_TOKEN_EXPIRES
    app.secret_key = settings.SECRET_KEY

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

    app.register_blueprint(auth_bp)
    app.register_blueprint(seeker_bp)
    app.register_blueprint(sponsor_bp)
    app.register_blueprint(root_bp)

    return app, jwt


def celery_init_app(app: Flask) -> Celery:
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


app, jwt = create_app()
celery = celery_init_app(app)


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return {'error': 'token_expired'}, 401


def seed_root():
    if not Identity.query.filter_by(category=IdentityRole.ROOT).first():
        root = Identity(name='Admin', email='admin@mail.com', category=IdentityRole.ROOT)
        root.password_digest = encode_password('Admin123')
        db.session.add(root)
        db.session.commit()


@app.before_request
def ensure_admin_exists():
    pass


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_root()

    app.run(debug=True)
