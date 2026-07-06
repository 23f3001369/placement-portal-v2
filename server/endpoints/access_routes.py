from flask import Blueprint, request
from controllers.account_ops import AccountManager
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('v1_auth', __name__, url_prefix='/api/v1/auth')
svc = AccountManager()


@auth_bp.route('/register/seeker', methods=['POST'])
def register_seeker():
    try:
        return {'message': svc.signup_seeker(request.get_json())}, 201
    except IntegrityError:
        return {'error': 'Email already registered'}, 409
    except KeyError as e:
        return {'error': f'Field required: {e}'}, 400


@auth_bp.route('/register/sponsor', methods=['POST'])
def register_sponsor():
    try:
        return {'message': svc.signup_sponsor(request.get_json())}, 201
    except IntegrityError:
        return {'error': 'Email already registered'}, 409
    except KeyError as e:
        return {'error': f'Field required: {e}'}, 400


@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        return svc.login(request.get_json()), 200
    except ValueError as e:
        return {'error': str(e)}, 401
    except PermissionError as e:
        return {'error': str(e)}, 403
    except KeyError as e:
        return {'error': str(e)}, 400
