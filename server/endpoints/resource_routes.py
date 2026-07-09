from flask import Blueprint, request, send_from_directory
from decorator import role_guard
from models import IdentityRole, Identity, Request, Confirmation, Seeker
from flask_jwt_extended import get_jwt_identity, jwt_required, get_jwt
import os

from controllers.account_ops import AccountManager
from controllers.placement_ops import PlacementOps
from controllers.analytics_ops import MetricCollector
from controllers.doc_ops import PDF_STORAGE
from tasks import export_csv, interview_reminder, monthly_placement_report
from celery.result import AsyncResult

seeker_bp = Blueprint('v1_seeker', __name__, url_prefix='/api/v1/seekers')
sponsor_bp = Blueprint('v1_sponsor', __name__, url_prefix='/api/v1/sponsors')
root_bp = Blueprint('v1_root', __name__, url_prefix='/api/v1/root')

acc_mgr = AccountManager()
place_mgr = PlacementOps()
metrics = MetricCollector()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RESUME_DIR = os.path.join(BASE_DIR, 'static', 'resume')


def _current():
    return Identity.query.get(int(get_jwt_identity()))


# ═══════════════════════════════════════════════════════════════════════════
# SEEKER
# ═══════════════════════════════════════════════════════════════════════════

@seeker_bp.route('/profile', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.SEEKER)
def manage_profile():
    person = _current()
    profile_id = person.seeker_ref.id

    if request.method == 'GET':
        try:
            return acc_mgr.seeker_detail(profile_id), 200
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
        return acc_mgr.seeker_update(profile_id, updates, cv), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except (PermissionError, RuntimeError) as e:
        return {'error': str(e)}, 403


@seeker_bp.route('/opportunities', methods=['GET'])
@role_guard(IdentityRole.SEEKER)
def seeker_browse():
    try:
        return place_mgr.browse(seeker_view=True), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@seeker_bp.route('/opportunity/<int:oid>', methods=['GET'])
@role_guard(IdentityRole.SEEKER)
def seeker_opportunity(oid):
    try:
        pid = _current().seeker_ref.id
        return place_mgr.detail(oid, as_seeker=True, seeker_id=pid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403


@seeker_bp.route('/submit-application', methods=['POST'])
@jwt_required()
def seeker_apply():
    try:
        identity = get_jwt()
        if identity.get('role') != IdentityRole.SEEKER.value:
            return {'error': 'unauthorized_role'}, 403
        pid = Identity.query.get(int(get_jwt_identity())).seeker_ref.id
        return place_mgr.submit(request.json.get('job_id'), pid)
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 405


@seeker_bp.route('/applications', methods=['GET'])
@role_guard(IdentityRole.SEEKER)
def seeker_apps():
    try:
        pid = _current().seeker_ref.id
        return place_mgr.query(as_seeker=True, seeker_id=pid), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@seeker_bp.route('/application/<int:rid>', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.SEEKER)
def seeker_app_detail(rid):
    pid = _current().seeker_ref.id

    if request.method == 'GET':
        try:
            return place_mgr.detail_one(rid, as_seeker=True, seeker_id=pid), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403

    try:
        return place_mgr.respond_offer(rid, pid, request.json.get('status')), 201
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@seeker_bp.route('/application/<int:rid>/offer', methods=['GET'])
@role_guard(IdentityRole.SEEKER)
def seeker_download_offer(rid):
    try:
        pid = _current().seeker_ref.id
        req = Request.query.get(rid)
        if not req:
            return {'error': 'Not found'}, 404
        if req.seeker_id != pid:
            return {'error': 'Unauthorized'}, 403
        if not req.offer_doc:
            return {'error': 'No offer available'}, 404
        return send_from_directory(PDF_STORAGE, req.offer_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@seeker_bp.route('/placement-letter', methods=['GET'])
@role_guard(IdentityRole.SEEKER)
def seeker_placement_letter():
    try:
        pid = _current().seeker_ref.id
        rec = Confirmation.query.filter_by(seeker_id=pid).first()
        if not rec:
            return {'error': 'No placement record'}, 404
        if not rec.agreement_doc:
            return {'error': 'No document available'}, 404
        return send_from_directory(PDF_STORAGE, rec.agreement_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@seeker_bp.route('/resume', methods=['GET'])
@role_guard(IdentityRole.SEEKER)
def seeker_view_cv():
    try:
        person = _current()
        profile = person.seeker_ref
        if not profile.cv_document:
            return {'error': 'No resume uploaded'}, 404
        return send_from_directory(RESUME_DIR, profile.cv_document, as_attachment=False)
    except Exception as e:
        return {'error': str(e)}, 500


@seeker_bp.route('/export/csv', methods=['POST'])
@role_guard(IdentityRole.SEEKER)
def seeker_export():
    try:
        uid = int(get_jwt_identity())
        task = export_csv.delay(user_id=uid, role=IdentityRole.SEEKER.value)
        return {'message': 'Export queued. You will receive an email.', 'task_id': task.id}, 202
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except Exception as e:
        return {'error': str(e)}, 500


# ═══════════════════════════════════════════════════════════════════════════
# SPONSOR
# ═══════════════════════════════════════════════════════════════════════════

@sponsor_bp.route('/profile', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_profile():
    org_id = _current().sponsor_ref.id

    if request.method == 'GET':
        try:
            return acc_mgr.firm_detail(org_id), 200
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
        return acc_mgr.firm_update(org_id, updates), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@sponsor_bp.route('/stats', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_stats():
    try:
        org_id = _current().sponsor_ref.id
        return metrics.per_sponsor(org_id), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@sponsor_bp.route('/opportunities', methods=['POST'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_create_posting():
    try:
        org_id = _current().sponsor_ref.id
        return {'message': place_mgr.create(org_id, request.get_json())}, 201
    except PermissionError as e:
        return {'error': str(e)}, 403
    except KeyError as e:
        return {'error': str(e)}, 400
    except Exception as e:
        return {'error': str(e)}, 500


@sponsor_bp.route('/opportunity/<int:oid>', methods=['GET', 'PATCH'])
@jwt_required()
def sponsor_opportunity(oid):
    identity = get_jwt()
    if identity.get('role') != IdentityRole.SPONSOR.value:
        return {'error': 'unauthorized_role'}, 403
    org_id = Identity.query.get(int(get_jwt_identity())).sponsor_ref.id

    if request.method == 'GET':
        try:
            return place_mgr.detail(oid, as_sponsor=True, sponsor_id=org_id), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403

    payload = request.get_json()
    if payload.get('approval_status'):
        try:
            return place_mgr.toggle(org_id, oid, payload['approval_status']), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403
        except ValueError as e:
            return {'error': str(e)}, 400
    try:
        return place_mgr.modify(org_id, oid, payload), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@sponsor_bp.route('/applications', methods=['GET'])
@jwt_required()
def sponsor_apps():
    try:
        identity = get_jwt()
        if identity.get('role') != IdentityRole.SPONSOR.value:
            return {'error': 'unauthorized_role'}, 403
        org_id = Identity.query.get(int(get_jwt_identity())).sponsor_ref.id
        return place_mgr.query(as_sponsor=True, sponsor_id=org_id), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@sponsor_bp.route('/opportunity/<int:oid>/applications', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_opportunity_apps(oid):
    try:
        org_id = _current().sponsor_ref.id
        return place_mgr.vacancy_apps(org_id, oid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403


@sponsor_bp.route('/application/<int:rid>', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_app_detail(rid):
    org_id = _current().sponsor_ref.id

    if request.method == 'GET':
        try:
            return place_mgr.detail_one(rid, as_sponsor=True, sponsor_id=org_id), 200
        except LookupError as e:
            return {'error': str(e)}, 404
        except PermissionError as e:
            return {'error': str(e)}, 403

    try:
        return place_mgr.advance(org_id, request.get_json(), rid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@sponsor_bp.route('/application/<int:rid>/interview', methods=['PATCH'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_schedule(rid):
    try:
        org_id = _current().sponsor_ref.id
        return place_mgr.schedule(org_id, rid, request.get_json()), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except ValueError as e:
        return {'error': str(e)}, 400


@sponsor_bp.route('/placements', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_placements():
    try:
        org_id = _current().sponsor_ref.id
        return place_mgr.sponsor_hirings(org_id), 200
    except LookupError as e:
        return {'error': str(e)}, 204


@sponsor_bp.route('/placement/<int:pid>', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_placement(pid):
    try:
        org_id = _current().sponsor_ref.id
        return place_mgr.hiring_detail(org_id, pid), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403


@sponsor_bp.route('/application/<int:rid>/offer', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_download_offer(rid):
    try:
        org_id = _current().sponsor_ref.id
        req = Request.query.get(rid)
        if not req:
            return {'error': 'Not found'}, 404
        if req.opening.firm_id != org_id:
            return {'error': 'Unauthorized'}, 403
        if not req.offer_doc:
            return {'error': 'No offer file'}, 404
        return send_from_directory(PDF_STORAGE, req.offer_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@sponsor_bp.route('/placement/<int:seeker_id>/letter', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_placement_letter(seeker_id):
    try:
        org_id = _current().sponsor_ref.id
        rec = Confirmation.query.filter_by(seeker_id=seeker_id).first()
        if not rec:
            return {'error': 'No record'}, 404
        if rec.sponsor_id != org_id:
            return {'error': 'Unauthorized'}, 403
        if not rec.agreement_doc:
            return {'error': 'No document'}, 404
        return send_from_directory(PDF_STORAGE, rec.agreement_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@sponsor_bp.route('/resume/<int:seeker_id>', methods=['GET'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_view_cv(seeker_id):
    try:
        org_id = _current().sponsor_ref.id
        app = Request.query.filter_by(seeker_id=seeker_id).join(
            Request.opening
        ).filter_by(firm_id=org_id).first()
        if not app:
            return {'error': 'No application found'}, 403
        profile = app.participant
        if not profile or not profile.cv_document:
            return {'error': 'No resume'}, 404
        return send_from_directory(RESUME_DIR, profile.cv_document, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@sponsor_bp.route('/report', methods=['POST'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_trigger_report():
    try:
        org_id = _current().sponsor_ref.id
        task = monthly_placement_report.delay(company_id=org_id)
        return {'message': 'Report queued. You will receive an email.', 'task_id': task.id}, 202
    except LookupError as e:
        return {'error': str(e)}, 404
    except Exception as e:
        return {'error': str(e)}, 500


@sponsor_bp.route('/export/csv', methods=['POST'])
@role_guard(IdentityRole.SPONSOR)
def sponsor_export():
    try:
        uid = int(get_jwt_identity())
        task = export_csv.delay(user_id=uid, role=IdentityRole.SPONSOR.value)
        return {'message': 'Export queued. You will receive an email.', 'task_id': task.id}, 202
    except LookupError as e:
        return {'error': str(e)}, 404
    except PermissionError as e:
        return {'error': str(e)}, 403
    except Exception as e:
        return {'error': str(e)}, 500


# ═══════════════════════════════════════════════════════════════════════════
# ROOT
# ═══════════════════════════════════════════════════════════════════════════

@root_bp.route('/stats', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_stats():
    return metrics.overview(), 200


@root_bp.route('/firms', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_firms():
    return acc_mgr.firm_roster(admin_only=True), 200


@root_bp.route('/firm/<int:uid>', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.ROOT)
def root_firm(uid):
    if request.method == 'GET':
        try:
            return acc_mgr.firm_detail(uid), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    try:
        return acc_mgr.firm_approve(uid, request.json.get('approval_status')), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except ValueError as e:
        return {'error': str(e)}, 400
    except RuntimeError as e:
        return {'error': str(e)}, 409


@root_bp.route('/firm/<int:uid>/block', methods=['PATCH'])
@role_guard(IdentityRole.ROOT)
def root_toggle_firm_block(uid):
    try:
        val = request.json.get('is_suspended')
        if val not in [True, False]:
            return {'error': 'Invalid value'}, 400
        return acc_mgr.firm_block(uid, val), 200
    except LookupError as e:
        return {'error': str(e)}, 404
    except ValueError as e:
        return {'error': str(e)}, 400


@root_bp.route('/opportunities', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_opportunities():
    return place_mgr.browse(), 200


@root_bp.route('/opportunity/<int:oid>', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.ROOT)
def root_opportunity(oid):
    if request.method == 'GET':
        try:
            return place_mgr.detail(oid), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    try:
        return place_mgr.review(oid, request.json.get('status'), is_admin=True), 200
    except ValueError as e:
        return {'error': str(e)}, 400
    except LookupError as e:
        return {'error': str(e)}, 404


@root_bp.route('/opportunity/<int:oid>/stats', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_opportunity_stats(oid):
    try:
        return metrics.per_posting(oid), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@root_bp.route('/seekers', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_seekers():
    return acc_mgr.seeker_roster(), 200


@root_bp.route('/seeker/<int:uid>', methods=['GET', 'PATCH'])
@role_guard(IdentityRole.ROOT)
def root_seeker(uid):
    if request.method == 'GET':
        try:
            return acc_mgr.seeker_detail(uid), 200
        except LookupError as e:
            return {'error': str(e)}, 404

    try:
        val = request.json.get('is_suspended')
        if val not in [True, False]:
            return {'error': 'Invalid value'}, 400
        return acc_mgr.seeker_block(uid, val), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@root_bp.route('/applications', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_apps():
    return place_mgr.query(), 200


@root_bp.route('/application/<int:rid>', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_app_detail(rid):
    try:
        return place_mgr.detail_one(rid), 200
    except LookupError as e:
        return {'error': str(e)}, 404


@root_bp.route('/seeker/<int:seeker_id>/applications', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_seeker_apps(seeker_id):
    return place_mgr.query(as_seeker=True, seeker_id=seeker_id), 200


@root_bp.route('/application/<int:rid>/offer', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_download_offer(rid):
    try:
        req = Request.query.get(rid)
        if not req:
            return {'error': 'Not found'}, 404
        if not req.offer_doc:
            return {'error': 'No file'}, 404
        return send_from_directory(PDF_STORAGE, req.offer_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@root_bp.route('/placement/<int:seeker_id>/letter', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_placement_letter(seeker_id):
    try:
        rec = Confirmation.query.filter_by(seeker_id=seeker_id).first()
        if not rec:
            return {'error': 'No record'}, 404
        if not rec.agreement_doc:
            return {'error': 'No document'}, 404
        return send_from_directory(PDF_STORAGE, rec.agreement_doc, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@root_bp.route('/placements', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_placements():
    return place_mgr.all_hirings(), 200


@root_bp.route('/seeker/<int:seeker_id>/resume', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_download_cv(seeker_id):
    try:
        profile = Seeker.query.get(seeker_id)
        if not profile or not profile.cv_document:
            return {'error': 'No resume'}, 404
        return send_from_directory(RESUME_DIR, profile.cv_document, as_attachment=True)
    except Exception as e:
        return {'error': str(e)}, 500


@root_bp.route('/trigger/interview-reminder', methods=['POST'])
@role_guard(IdentityRole.ROOT)
def root_trigger_interviews():
    task = interview_reminder.delay()
    return {'message': 'Interview reminders queued', 'task_id': task.id}, 202


@root_bp.route('/trigger/monthly-report', methods=['POST'])
@role_guard(IdentityRole.ROOT)
def root_trigger_reports():
    task = monthly_placement_report.delay(admin_only=True)
    return {'message': 'Monthly report queued. You will receive an email.', 'task_id': task.id}, 202


@root_bp.route('/task/<string:task_id>', methods=['GET'])
@role_guard(IdentityRole.ROOT)
def root_task_status(task_id):
    res = AsyncResult(task_id)
    if res.state == 'PENDING':
        return {'state': 'PENDING', 'message': 'Running'}, 202
    if res.state == 'SUCCESS':
        return {'state': 'SUCCESS', 'result': res.result}, 200
    if res.state == 'FAILURE':
        return {'state': 'FAILURE', 'error': str(res.result)}, 500
    return {'state': res.state}, 200
