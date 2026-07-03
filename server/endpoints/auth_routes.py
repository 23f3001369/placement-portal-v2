from flask import Blueprint, request
from controllers.gateway_controller import AuthService
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth_routes', __name__, url_prefix='/api/gateway')
svc = AuthService()


@auth_bp.route('/register/candidate', methods=['POST'])
def register_candidate():
    try:
        return {'message': svc.register_candidate(request.get_json())}, 201
    except KeyError as e:
        return {'error': f'Missing field: {str(e)}'}, 400
    except IntegrityError:
        return {'error': 'Email already registered'}, 409


@auth_bp.route('/register/employer', methods=['POST'])
def register_employer():
    try:
        return {'message': svc.register_employer(request.get_json())}, 201
    except KeyError as e:
        return {'error': f'Missing field: {str(e)}'}, 400
    except IntegrityError:
        return {'error': 'Email already registered'}, 409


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
