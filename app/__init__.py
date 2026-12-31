import os

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import text

from app.config import ROOT, build_config
from app.extensions import csrf, db, login_manager, migrate
from app.executors.actions import action_risk
from app.presentation import (
    audit_facts,
    audit_message,
    badge_class,
    format_clock,
    incident_event_title,
    incident_status_label,
    execution_result_label,
    job_duration_seconds,
    job_mode,
    job_outcome_label,
    job_status_label,
    retry_decision,
    trigger_label,
    verification_label,
    verification_stage,
    verification_summary,
)

def _auto_remediation_enabled(app):
    with app.app_context():
        try:
            from app.services.settings import auto_execution_enabled

            return auto_execution_enabled()
        except Exception:
            db.session.rollback()
            return bool(app.config.get("AUTO_REMEDIATION_ENABLED", False))


PUBLIC_ENDPOINTS = {
    "healthz",
    "auth.login",
    "auth.microsoft",
    "auth.callback",
    "static",
    "index",
    "webhooks.alertmanager",
}


def create_app(test_config=None):
    load_dotenv(override=False)
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(build_config())
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db, directory=str(ROOT / "migrations"), render_as_batch=True)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app import models

    @login_manager.user_loader
    def load_user(user_id):
        user = db.session.get(models.User, int(user_id))
        if user is None or not user.is_active:
            return None
        return user

    from app.blueprints import register_blueprints
    from app.cli import register_cli

    register_blueprints(app)
    register_cli(app)

    with app.app_context():
        try:
            from app.services.recovery import reconcile_interrupted_jobs

            reconcile_interrupted_jobs()
        except Exception:
            db.session.rollback()

    from app.services.approval_expiry import start_approval_expiry
    from app.services.liveboard import start_live_board

    start_live_board(app)
    start_approval_expiry(app)

    @app.get("/healthz")
    def healthz():
        try:
            db.session.execute(text("SELECT 1"))
            database = "ok"
        except Exception:
            database = "error"
        if database == "ok":
            try:
                from app.services.approval import expire_pending

                expire_pending()
            except Exception:
                db.session.rollback()
                app.logger.exception("Approval expiry sweep failed")
        body = {"status": "ok" if database == "ok" else "degraded", "database": database}
        return jsonify(body), 200 if database == "ok" else 503

    @app.get("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard.index"))
        return redirect(url_for("auth.login"))

    @app.before_request
    def sync_lab_inventory():
        if app.config.get("_INVENTORY_SYNCED"):
            return None
        app.config["_INVENTORY_SYNCED"] = True
        try:
            from app.services.inventory_sync import sync_inventory

            sync_inventory()
        except Exception:
            db.session.rollback()
        return None

    @app.before_request
    def require_login():
        if request.endpoint in PUBLIC_ENDPOINTS or request.endpoint is None:
            return None
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login", next=request.path))
        return None

    @app.template_filter("dt")
    def format_dt(value):
        return format_clock(value) if value else "—"

    @app.context_processor
    def inject_ui():
        return {
            "action_risk": action_risk,
            "audit_facts": audit_facts,
            "audit_message": audit_message,
            "badge_class": badge_class,
            "grafana_url": app.config.get("GRAFANA_BASE_URL", ""),
            "job_status_label": job_status_label,
            "job_outcome_label": job_outcome_label,
            "execution_result_label": execution_result_label,
            "job_duration_seconds": job_duration_seconds,
            "trigger_label": trigger_label,
            "verification_label": verification_label,
            "verification_summary": verification_summary,
            "verification_stage": verification_stage,
            "retry_decision": retry_decision,
            "job_mode": job_mode,
            "incident_status_label": incident_status_label,
            "incident_event_title": incident_event_title,
            "auto_remediation_enabled": _auto_remediation_enabled(app),
            "automation_executor": app.config.get("AUTOMATION_EXECUTOR", "mock"),
        }

    @app.errorhandler(400)
    def bad_request(_exc):
        return render_template("errors/400.html"), 400

    @app.errorhandler(403)
    def forbidden(_exc):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def missing(_exc):
        return render_template("errors/404.html"), 404

    return app
