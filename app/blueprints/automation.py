from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import select

from app.authz import roles_required
from app.executors.actions import ACTIONS, SERVICE_LABELS, action_risk
from app.extensions import db
from app.forms import JobForm
from app.models import ApprovalRequest, AuditLog, AutomationJob, Server
from app.presentation import job_outcome_label
from app.services.approval import (
    PENDING,
    ApprovalForbidden,
    ApprovalPending,
    can_decide,
    decide,
    expire_pending,
)
from app.services.automation import (
    REJECTED_PARAMETER_KEYS,
    AutomationRejected,
    RemediationUnavailable,
    dispatch,
    enqueue_job,
    retry_job,
)
from app.services.checks import management_block, management_refusal, management_status
from app.services.remediation import (
    LAB_ACTIONS,
    TARGET_ACTIONS,
    actions_for,
    blocked_reason,
    job_auto_context,
    trigger_manual_remediation,
)
from app.services.runbooks import runbook_for, runbook_page

bp = Blueprint("automation", __name__, url_prefix="/automation")

FORM_KEYS = {
    "csrf_token",
    "server_id",
    "action_key",
    "service_name",
    "container_name",
    "path",
    "service",
    "mode",
    "simulate",
    "submit",
}


def _prepare_form():
    form = JobForm()
    servers = db.session.scalars(select(Server).where(Server.is_active.is_(True))).all()
    order = {"WEB01": 0, "APP01": 1, "WIN01": 2, "AZURE01": 3}
    servers = sorted(servers, key=lambda server: (order.get((server.name or "").upper(), 9), server.name or ""))
    choices = [
        (server.id, f"{server.name} ({server.environment})")
        for server in servers
        if (server.name or "").upper() in LAB_ACTIONS
    ]
    form.server_id.choices = choices or [(0, "No lab target")]
    return form


@bp.get("/")
def index():
    jobs = db.session.scalars(select(AutomationJob).order_by(AutomationJob.created_at.desc()).limit(100)).all()
    form = _prepare_form()
    notices = []
    blocks = {}
    for server in db.session.scalars(select(Server).where(Server.is_active.is_(True)).order_by(Server.name)):
        if (server.name or "").upper() not in LAB_ACTIONS:
            continue
        channel = management_status(server)
        reason = management_block(server) or blocked_reason(server)
        if reason:
            prefix = f"{server.name}: " if channel and channel.get("status") == "DOWN" else ""
            notices.append(f"{prefix}{reason}")
        if reason:
            blocks[str(server.id)] = reason
    return render_template(
        "automation/list.html",
        jobs=jobs,
        form=form,
        actions=ACTIONS,
        action_risks={key: action_risk(key).upper() for key in ACTIONS},
        target_actions={
            name: [
                {"service": SERVICE_LABELS.get(item[0], item[0]), "action": item[0]}
                for item in items
            ]
            for name, items in TARGET_ACTIONS.items()
        },
        unreachable_notices=notices,
        management_blocks=blocks,
    )


@bp.post("/jobs")
@roles_required("operator", "admin")
def create_job():
    if REJECTED_PARAMETER_KEYS & set(request.form.keys()):
        abort(400)
    if set(request.form.keys()) - FORM_KEYS:
        abort(400)
    form = _prepare_form()
    if not form.validate_on_submit():
        abort(400)
    action = ACTIONS.get(form.action_key.data)
    server = db.session.get(Server, form.server_id.data)
    if action is None or server is None or form.mode.data != "MANUAL":
        abort(400)
    allowed = next((item for item in actions_for(server.name) if item[0] == action.key), None)
    expected_service = SERVICE_LABELS.get(action.key)
    posted_service = form.service.data or expected_service
    posted_mode = form.mode.data or "MANUAL"
    if allowed is None or posted_service != expected_service or posted_mode != "MANUAL":
        flash("Choose the service and action that belong to this target.", "warning")
        return redirect(url_for("automation.index"))
    parameters = dict(allowed[1])
    if current_app.config.get("AUTOMATION_EXECUTOR") == "mock" and form.simulate.data:
        parameters["simulate"] = form.simulate.data
    try:
        job = trigger_manual_remediation(
            server,
            action.key,
            parameters,
            current_user,
        )
    except ApprovalPending as pending:
        incident_id = pending.request.incident_id
        incident_note = f" Incident INC-{incident_id:03d} is linked." if incident_id else ""
        flash(
            f"Approval request {pending.request.id} is PENDING_APPROVAL.{incident_note} The playbook was not started.",
            "warning",
        )
        return redirect(url_for("automation.approval_detail", request_id=pending.request.id))
    except ApprovalForbidden:
        abort(403)
    except AutomationRejected:
        abort(400)
    except RemediationUnavailable as exc:
        refusal = management_refusal(server, action.key)
        if refusal is None:
            flash(getattr(exc, "reason", None) or str(exc), "warning")
            return redirect(url_for("automation.index"))
        job = enqueue_job(
            server_id=server.id,
            action_key=action.key,
            parameters=parameters,
            trigger_source="manual",
            requested_by=current_user.id,
        )
        job = dispatch(job.id, actor=current_user)
        flash(job.block_reason or "Management channel is down. The playbook was not started.", "warning")
        return redirect(url_for("automation.detail", job_id=job.id))
    flash(
        job.block_reason or f"Job {job.id} finished with status {job_outcome_label(job)}.",
        "success" if job.status == "succeeded" else "warning",
    )
    return redirect(url_for("automation.detail", job_id=job.id))


@bp.get("/jobs/<int:job_id>")
def detail(job_id):
    job = db.session.get(AutomationJob, job_id)
    if job is None:
        abort(404)
    audits = db.session.scalars(
        select(AuditLog)
        .where(AuditLog.resource_type == "automation_job", AuditLog.resource_id == str(job.id))
        .order_by(AuditLog.created_at.desc())
    ).all()
    retries = db.session.scalars(
        select(AutomationJob).where(AutomationJob.retry_of_job_id == job.id).order_by(AutomationJob.id)
    ).all()
    active_job = None
    if job.final_status == "DUPLICATE_SKIPPED" and job.server_id and job.action_key:
        active_job = db.session.scalar(
            select(AutomationJob)
            .where(
                AutomationJob.server_id == job.server_id,
                AutomationJob.action_key == job.action_key,
                AutomationJob.status.in_(("queued", "running")),
                AutomationJob.id != job.id,
            )
            .order_by(AutomationJob.id.desc())
        )
    approval = db.session.scalar(select(ApprovalRequest).where(ApprovalRequest.job_id == job.id))
    return render_template(
        "automation/detail.html",
        job=job,
        audits=audits,
        retries=retries,
        auto=job_auto_context(job),
        runbook=runbook_for(job.action_key, job.final_status or job_outcome_label(job)),
        active_job=active_job,
        approval=approval,
    )


@bp.get("/runbooks/<slug>")
def runbook(slug):
    page = runbook_page(slug)
    if page is None:
        abort(404)
    from app.services.runbooks import ACTION_RUNBOOKS

    action_key = next((key for key, item in ACTION_RUNBOOKS.items() if item == slug), None)
    if action_key is not None:
        page = {**page, "risk": action_risk(action_key).upper()}
    return render_template("automation/runbook.html", runbook=page)


@bp.post("/jobs/<int:job_id>/retry")
@roles_required("operator", "admin")
def retry(job_id):
    try:
        job = retry_job(job_id, current_user)
    except ApprovalPending as pending:
        flash(
            f"Approval request {pending.request.id} is PENDING_APPROVAL. The playbook was not started.",
            "warning",
        )
        return redirect(url_for("automation.approval_detail", request_id=pending.request.id))
    except ApprovalForbidden:
        abort(403)
    except RemediationUnavailable as exc:
        flash(exc.reason, "warning")
        return redirect(url_for("automation.detail", job_id=job_id))
    except AutomationRejected:
        flash("This job cannot be retried.", "warning")
        return redirect(url_for("automation.detail", job_id=job_id))
    flash(
        job.block_reason or f"Retry job {job.id} finished with status {job_outcome_label(job)}.",
        "success" if job.status == "succeeded" else "warning",
    )
    return redirect(url_for("automation.detail", job_id=job.id))


@bp.get("/approvals")
def approvals():
    expire_pending()
    rows = db.session.scalars(select(ApprovalRequest).order_by(ApprovalRequest.requested_at.desc()).limit(100)).all()
    pending = [row for row in rows if row.status == PENDING]
    history = [row for row in rows if row.status != PENDING]
    return render_template(
        "automation/approvals.html",
        pending=pending,
        history=history,
        decidable={row.id for row in pending if can_decide(current_user, row)},
    )


@bp.get("/approvals/<int:request_id>")
def approval_detail(request_id):
    expire_pending()
    approval = db.session.get(ApprovalRequest, request_id)
    if approval is None:
        abort(404)
    audits = db.session.scalars(
        select(AuditLog)
        .where(AuditLog.resource_type == "approval_request", AuditLog.resource_id == str(approval.id))
        .order_by(AuditLog.created_at.desc())
    ).all()
    return render_template(
        "automation/approval_detail.html",
        approval=approval,
        audits=audits,
        can_decide=can_decide(current_user, approval),
    )


@bp.post("/approvals/<int:request_id>/approve")
@roles_required("admin")
def approve_request(request_id):
    return _decide(request_id, "APPROVED", "")


@bp.post("/approvals/<int:request_id>/reject")
@roles_required("admin")
def reject_request(request_id):
    return _decide(request_id, "REJECTED", (request.form.get("reason") or "").strip())


def _decide(request_id, decision, reason):
    if decision == "REJECTED" and not reason:
        flash("A reject reason is required.", "warning")
        return redirect(url_for("automation.approval_detail", request_id=request_id))
    try:
        approval = decide(request_id, current_user, decision, reason)
    except ApprovalForbidden:
        abort(403)
    if approval.status == "APPROVED" and approval.job_id:
        flash(f"Approved. Job {approval.job_id} finished with status {approval.final_status}.", "success")
        return redirect(url_for("automation.detail", job_id=approval.job_id))
    flash(f"Approval request {approval.id} is {approval.status}. The playbook was not started.", "warning")
    return redirect(url_for("automation.approval_detail", request_id=approval.id))
