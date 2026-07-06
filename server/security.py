from werkzeug.security import generate_password_hash, check_password_hash


def encode_password(raw):
    return generate_password_hash(raw)


def verify_password(stored, raw):
    return check_password_hash(stored, raw)
