from flask import Blueprint, request
from controllers.account_ops import UserService
from sqlalchemy.exc import IntegrityError

# public auth routes — no role guard here
auth_bp = Blueprint('v1_auth', __name__, url_prefix='/api/v1/auth')
svc = UserService()


@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    try:
        return {'message': svc.signup_student(request.get_json())}, 201
    except ValueError as e:
        return {"error": str(e)}, 400
    except IntegrityError:
        return {"error": "Email already registered"}, 409
    except KeyError as e:
        return {'error': f'Field required: {e}'}, 400


@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    try:
        return {'message': svc.signup_company(request.get_json())}, 201
    except ValueError as e:
        return {"error": str(e)}, 400
    except IntegrityError:
        return {'error': 'Email already registered'}, 409
    except KeyError as e:
        return {'error': f'Field required: {e}'}, 400



@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        return svc.login(request.get_json()), 200
    except ValueError as e:
        return {"error": str(e)}, 401
    except PermissionError as e:
        return {'error': str(e)}, 403
    except KeyError as e:
        return {'error': str(e)}, 400
