from flask import Blueprint, current_app, jsonify, request

from app.extensions import csrf, db
from app.services.alert_webhook import ingest_alertmanager_payload, webhook_token_is_valid
from app.services.audit import record

bp = Blueprint("webhooks", __name__)


@bp.post("/api/alerts/webhook")
@csrf.exempt
def alertmanager():
    token = request.headers.get("X-Webhook-Token") or ""
    authorization = request.headers.get("Authorization", "")
    if authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
    if not webhook_token_is_valid(token):
        return jsonify({"status": "error", "message": "unauthorized"}), 401
    payload = request.get_json(silent=True)
    try:
        result = ingest_alertmanager_payload(payload)
    except Exception as exc:
        db.session.rollback()
        current_app.logger.exception("Alertmanager ingest failed")
        record(
            "alertmanager.unavailable",
            "alertmanager",
            "MON01",
            {"message": f"Alertmanager ingest failed: {exc}", "status": "DOWN"},
            system=True,
        )
        return jsonify({"status": "error", "message": "alertmanager ingest failed"}), 503
    if not result.accepted:
        return jsonify({"status": "error", "message": result.message}), 400
    return jsonify({"status": "ok", "message": result.message}), 202
