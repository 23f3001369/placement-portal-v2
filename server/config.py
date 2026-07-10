import os
from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()


class Settings:
    # all values come from .env — keep it in root of server/
    SECRET_KEY = os.getenv('SECRET_KEY')
    DATABASE_URI = os.getenv('DATABASE_URI')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    FRONTEND_URL = os.getenv('FRONTEND_URL')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=3)

    # smtp config for Flask-Mail
    MAIL_SERVER = os.getenv('MAIL_SERVER')
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_USERNAME')

    # redis URLs — separate instances for cache vs broker
    BROKER_URL = os.getenv('BROKER_URL')
    RESULT_BACKEND = os.getenv('RESULT_BACKEND')
    REDIS_CACHE_URL = os.getenv('REDIS_CACHE_URL')


settings = Settings()
