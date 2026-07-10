from flask import Blueprint, request, send_from_directory
from decorator import role_guard
from models import UserRole, User, Application, Hire, Student
from flask_jwt_extended import get_jwt_identity, jwt_required, get_jwt
import os

from controllers.account_ops import UserService
from controllers.placement_ops import HireService
from controllers.analytics_ops import StatsService
from controllers.doc_ops import PDF_STORAGE
from tasks import export_csv, interview_reminder, monthly_placement_report
from celery.result import AsyncResult


student_bp = Blueprint('v1_student', __name__, url_prefix='/api/v1/students')
company_bp = Blueprint('v1_company', __name__, url_prefix='/api/v1/companies')
admin_bp = Blueprint('v1_admin', __name__, url_prefix='/api/v1/admin')

user_svc = UserService()
hire_svc = HireService()
stats_svc = StatsService()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RESUME_DIR = os.path.join(BASE_DIR, 'static', 'resume')


def _current():
    return User.query.get(int(get_jwt_identity()))


# ═══════════════════════════════════════════════════════════════════════════
# STUDENT
# ═══════════════════════════════════════════════════════════════════════════

@student_bp.route('/profile', methods=['GET', 'PATCH'])
@role_guard(UserRole.STUDENT)
def manage_profile():
    person = _current()
    profile_id = person.student_profile.id

    if request.method == 'GET':
        try:
            return user_svc.student_detail(profile_id), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    updates = {}
    cv = None
    for field in ['skills', 'gpa']:
        val = request.form.get(field)
        if val is not None:
            updates[field] = val
    cv = request.files.get('resume')

    if not updates and not cv:
        return {'error': 'Nothing to update'}, 400

    try:
        return user_svc.student_update(profile_id, updates, cv), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except (PermissionError, RuntimeError) as e:
        return {'error': str(e)}, 403


@student_bp.route('/opportunities', methods=['GET'])
@role_guard(UserRole.STUDENT)
def student_browse():
    try:
        return hire_svc.browse(student_view=True), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@student_bp.route('/opportunity/<int:oid>', methods=['GET'])
@role_guard(UserRole.STUDENT)
def student_job(oid):
    try:
        pid = _current().student_profile.id
        return hire_svc.detail(oid, as_student=True, student_id=pid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403


@student_bp.route('/submit-application', methods=['POST'])
@jwt_required()
def student_apply():
    try:
        identity = get_jwt()
        if identity.get('role') != UserRole.STUDENT.value:
            return {'error': 'unauthorized_role'}, 403
        pid = User.query.get(int(get_jwt_identity())).student_profile.id
        return hire_svc.apply(request.json.get('job_id'), pid)
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 405


@student_bp.route('/applications', methods=['GET'])
@role_guard(UserRole.STUDENT)
def student_apps():
    try:
        pid = _current().student_profile.id
        return hire_svc.list_all(as_student=True, student_id=pid), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@student_bp.route('/application/<int:rid>', methods=['GET', 'PATCH'])
@role_guard(UserRole.STUDENT)
def student_app_detail(rid):
    pid = _current().student_profile.id

    if request.method == 'GET':
        try:
            return hire_svc.get_one(rid, as_student=True, student_id=pid), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403

    try:
        return hire_svc.handle_offer(rid, pid, request.json.get('status')), 201
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@student_bp.route('/application/<int:rid>/offer', methods=['GET'])
@role_guard(UserRole.STUDENT)
def student_download_offer(rid):
    try:
        pid = _current().student_profile.id
        req = Application.query.get(rid)
        if not req:
            return {'error': 'Not found'}, 404
        if req.student_id != pid:
            return {'error': 'Unauthorized'}, 403
        if not req.offer_doc:
            return {'error': 'No offer available'}, 404
        return send_from_directory(PDF_STORAGE, req.offer_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@student_bp.route('/placement-letter', methods=['GET'])
@role_guard(UserRole.STUDENT)
def student_letter():
    try:
        pid = _current().student_profile.id
        rec = Hire.query.filter_by(student_id=pid).first()
        if not rec:
            return {'error': 'No placement record'}, 404
        if not rec.agreement_doc:
            return {'error': 'No document available'}, 404
        return send_from_directory(PDF_STORAGE, rec.agreement_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@student_bp.route('/resume', methods=['GET'])
@role_guard(UserRole.STUDENT)
def student_cv():
    try:
        person = _current()
        profile = person.student_profile
        if not profile.cv_document:
            return {'error': 'No resume uploaded'}, 404
        return send_from_directory(RESUME_DIR, profile.cv_document, as_attachment=False)
    except Exception as e:
        return {'error': str(e)}, 500


@student_bp.route('/export/csv', methods=['POST'])
@role_guard(UserRole.STUDENT)
def student_export():
    try:
        uid = int(get_jwt_identity())
        task = export_csv.delay(user_id=uid, role=UserRole.STUDENT.value)
        return {'message': 'Export queued. You will receive an email.', 'task_id': task.id}, 202
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except Exception as e:
        return {'error': str(e)}, 500


# ═══════════════════════════════════════════════════════════════════════════
# COMPANY
# ═══════════════════════════════════════════════════════════════════════════

@company_bp.route('/profile', methods=['GET', 'PATCH'])
@role_guard(UserRole.COMPANY)
def company_profile():
    company_id = _current().company_profile.id

    if request.method == 'GET':
        try:
            return user_svc.company_detail(company_id), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    updates = {}
    for field in ['name', 'contact_email', 'about', 'industry', 'location', 'website_link']:
        val = request.json.get(field)
        if val is not None:
            updates[field] = val

    if not updates:
        return {'error': 'Nothing to update'}, 400

    try:
        return user_svc.company_update(company_id, updates), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@company_bp.route('/stats', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_stats():
    try:
        company_id = _current().company_profile.id
        return stats_svc.per_company(company_id), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@company_bp.route('/opportunities', methods=['POST'])
@role_guard(UserRole.COMPANY)
def company_create_job():
    try:
        company_id = _current().company_profile.id
        return {'message': hire_svc.create(company_id, request.get_json())}, 201
    except PermissionError as e:
        return {'error': str(e)}, 403
    except KeyError as e:
        return {'error': str(e)}, 400
    except Exception as e:
        return {'error': str(e)}, 500


@company_bp.route('/opportunity/<int:oid>', methods=['GET', 'PATCH'])
@jwt_required()
def company_job(oid):
    identity = get_jwt()
    if identity.get('role') != UserRole.COMPANY.value:
        return {'error': 'unauthorized_role'}, 403
    company_id = User.query.get(int(get_jwt_identity())).company_profile.id

    if request.method == 'GET':
        try:
            return hire_svc.detail(oid, as_company=True, company_id=company_id), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403

    payload = request.get_json()
    if payload.get('approval_status'):
        try:
            return hire_svc.freeze(company_id, oid, payload['approval_status']), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403
        except ValueError as e:
            return {'error': str(e)}, 400
    try:
        return hire_svc.edit(company_id, oid, payload), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@company_bp.route('/applications', methods=['GET'])
@jwt_required()
def company_apps():
    try:
        identity = get_jwt()
        if identity.get('role') != UserRole.COMPANY.value:
            return {'error': 'unauthorized_role'}, 403
        company_id = User.query.get(int(get_jwt_identity())).company_profile.id
        return hire_svc.list_all(as_company=True, company_id=company_id), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@company_bp.route('/opportunity/<int:oid>/applications', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_job_apps(oid):
    try:
        company_id = _current().company_profile.id
        return hire_svc.job_apps(company_id, oid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403


@company_bp.route('/application/<int:rid>', methods=['GET', 'PATCH'])
@role_guard(UserRole.COMPANY)
def company_app_detail(rid):
    company_id = _current().company_profile.id

    if request.method == 'GET':
        try:
            return hire_svc.get_one(rid, as_company=True, company_id=company_id), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403

    try:
        return hire_svc.update_status(company_id, request.get_json(), rid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@company_bp.route('/application/<int:rid>/interview', methods=['PATCH'])
@role_guard(UserRole.COMPANY)
def company_schedule(rid):
    try:
        company_id = _current().company_profile.id
        return hire_svc.schedule(company_id, rid, request.get_json()), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@company_bp.route('/placements', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_hires():
    try:
        company_id = _current().company_profile.id
        return hire_svc.company_hires(company_id), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@company_bp.route('/placement/<int:pid>', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_hire(pid):
    try:
        company_id = _current().company_profile.id
        return hire_svc.hire_detail(company_id, pid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403


@company_bp.route('/application/<int:rid>/offer', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_download_offer(rid):
    try:
        company_id = _current().company_profile.id
        req = Application.query.get(rid)
        if not req:
            return {'error': 'Not found'}, 404
        if req.job.company_id != company_id:
            return {'error': 'Unauthorized'}, 403
        if not req.offer_doc:
            return {'error': 'No offer file'}, 404
        return send_from_directory(PDF_STORAGE, req.offer_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@company_bp.route('/placement/<int:seeker_id>/letter', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_letter(seeker_id):
    try:
        company_id = _current().company_profile.id
        rec = Hire.query.filter_by(student_id=seeker_id).first()
        if not rec:
            return {'error': 'No record'}, 404
        if rec.company_id != company_id:
            return {'error': 'Unauthorized'}, 403
        if not rec.agreement_doc:
            return {'error': 'No document'}, 404
        return send_from_directory(PDF_STORAGE, rec.agreement_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@company_bp.route('/resume/<int:seeker_id>', methods=['GET'])
@role_guard(UserRole.COMPANY)
def company_cv(seeker_id):
    try:
        company_id = _current().company_profile.id
        app = Application.query.filter_by(student_id=seeker_id).join(
            Application.job
        ).filter_by(company_id=company_id).first()
        if not app:
            return {'error': 'No application found'}, 403
        profile = app.student
        if not profile or not profile.cv_document:
            return {'error': 'No resume'}, 404
        return send_from_directory(RESUME_DIR, profile.cv_document, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@company_bp.route('/report', methods=['POST'])
@role_guard(UserRole.COMPANY)
def company_report():
    try:
        company_id = _current().company_profile.id
        task = monthly_placement_report.delay(company_id=company_id)
        return {'message': 'Report queued. You will receive an email.', 'task_id': task.id}, 202
    except LookupError as e:
        return {'error': str(e)}, 404
    except Exception as e:
        return {'error': str(e)}, 500


@company_bp.route('/export/csv', methods=['POST'])
@role_guard(UserRole.COMPANY)
def company_export():
    try:
        uid = int(get_jwt_identity())
        task = export_csv.delay(user_id=uid, role=UserRole.COMPANY.value)
        return {'message': 'Export queued. You will receive an email.', 'task_id': task.id}, 202
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except Exception as e:
        return {'error': str(e)}, 500


# ═══════════════════════════════════════════════════════════════════════════
# ADMIN
# ═══════════════════════════════════════════════════════════════════════════

@admin_bp.route('/stats', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_stats():
    return stats_svc.overview(), 200


@admin_bp.route('/firms', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_companies():
    return user_svc.company_roster(admin_only=True), 200


@admin_bp.route('/firm/<int:uid>', methods=['GET', 'PATCH'])
@role_guard(UserRole.ADMIN)
def admin_company(uid):
    if request.method == 'GET':
        try:
            return user_svc.company_detail(uid), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    try:
        return user_svc.company_approve(uid, request.json.get('approval_status')), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except ValueError as e:
        return {'error': str(e)}, 400
    except RuntimeError as e:
        return {'error': str(e)}, 409


@admin_bp.route('/firm/<int:uid>/block', methods=['PATCH'])
@role_guard(UserRole.ADMIN)
def admin_company_block(uid):
    try:
        val = request.json.get('is_suspended')
        if val not in [True, False]:
            return {'error': 'Invalid value'}, 400
        return user_svc.company_block(uid, val), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except ValueError as e:
        return {'error': str(e)}, 400


@admin_bp.route('/opportunities', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_jobs():
    return hire_svc.browse(), 200


@admin_bp.route('/opportunity/<int:oid>', methods=['GET', 'PATCH'])
@role_guard(UserRole.ADMIN)
def admin_job(oid):
    if request.method == 'GET':
        try:
            return hire_svc.detail(oid), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    try:
        return hire_svc.review_job(oid, request.json.get('status'), is_admin=True), 200
    except ValueError as e:
        return {'error': str(e)}, 400
    except LookupError as e:
        return {'error': str(e)}, 404


@admin_bp.route('/opportunity/<int:oid>/stats', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_job_stats(oid):
    try:
        return stats_svc.per_job(oid), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@admin_bp.route('/seekers', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_students():
    return user_svc.student_roster(), 200


@admin_bp.route('/seeker/<int:uid>', methods=['GET', 'PATCH'])
@role_guard(UserRole.ADMIN)
def admin_student(uid):
    if request.method == 'GET':
        try:
            return user_svc.student_detail(uid), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    try:
        val = request.json.get('is_suspended')
        if val not in [True, False]:
            return {'error': 'Invalid value'}, 400
        return user_svc.student_block(uid, val), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@admin_bp.route('/applications', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_apps():
        return hire_svc.list_all(), 200


@admin_bp.route('/application/<int:rid>', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_app_detail(rid):
    try:
        return hire_svc.get_one(rid), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@admin_bp.route('/seeker/<int:seeker_id>/applications', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_student_apps(seeker_id):
    return hire_svc.list_all(as_student=True, student_id=seeker_id), 200


@admin_bp.route('/application/<int:rid>/offer', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_download_offer(rid):
    try:
        req = Application.query.get(rid)
        if not req:
            return {'error': 'Not found'}, 404
        if not req.offer_doc:
            return {'error': 'No file'}, 404
        return send_from_directory(PDF_STORAGE, req.offer_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@admin_bp.route('/placement/<int:seeker_id>/letter', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_letter(seeker_id):
    try:
        rec = Hire.query.filter_by(student_id=seeker_id).first()
        if not rec:
            return {'error': 'No record'}, 404
        if not rec.agreement_doc:
            return {'error': 'No document'}, 404
        return send_from_directory(PDF_STORAGE, rec.agreement_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@admin_bp.route('/placements', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_hires():
    return hire_svc.all_hires(), 200


@admin_bp.route('/seeker/<int:seeker_id>/resume', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_cv(seeker_id):
    try:
        profile = Student.query.get(seeker_id)
        if not profile or not profile.cv_document:
            return {'error': 'No resume'}, 404
        return send_from_directory(RESUME_DIR, profile.cv_document, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@admin_bp.route('/trigger/interview-reminder', methods=['POST'])
@role_guard(UserRole.ADMIN)
def admin_trigger_interviews():
    task = interview_reminder.delay()
    return {'message': 'Interview reminders queued', 'task_id': task.id}, 202


@admin_bp.route('/trigger/monthly-report', methods=['POST'])
@role_guard(UserRole.ADMIN)
def admin_trigger_reports():
    task = monthly_placement_report.delay(admin_only=True)
    return {'message': 'Monthly report queued. You will receive an email.', 'task_id': task.id}, 202


@admin_bp.route('/task/<string:task_id>', methods=['GET'])
@role_guard(UserRole.ADMIN)
def admin_task_status(task_id):
    res = AsyncResult(task_id)
    if res.state == 'PENDING':
        return {'state': 'PENDING', 'message': 'Running'}, 202
    if res.state == 'SUCCESS':
        return {'state': 'SUCCESS', 'result': res.result}, 200
    if res.state == 'FAILURE':
        return {'state': 'FAILURE', 'error': str(res.result)}, 500
    return {'state': res.state}, 200
