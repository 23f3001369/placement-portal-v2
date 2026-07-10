from functools import wraps
from flask_jwt_extended import jwt_required, get_jwt
from flask import request as flask_req
import logging

logger = logging.getLogger(__name__)


# decorator that checks JWT role claim against the required role
# used on every protected route across all blueprints
def role_guard(required_role):
    def middleware(fn):
        @wraps(fn)
        @jwt_required()
        def secured(*args, **kwargs):
            identity = get_jwt()
            caller_role = identity.get('role')
            if caller_role != required_role.value:
                logger.warning(
                    'Role mismatch: expected=%s got=%s path=%s',
                    required_role.value, caller_role, flask_req.path
                )
                return {
                    'ok': False,
                    'error': 'unauthorized_role',
                    'message': f'This endpoint requires {required_role.value} privileges'
                }, 403
            return fn(*args, **kwargs)
        return secured
    return middleware
