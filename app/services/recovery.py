"""Reconcile work that a restarted process can no longer see in flight."""

from sqlalchemy import select
from sqlalchemy.exc import OperationalError, ProgrammingError

from app.extensions import db
from app.models import ApprovalRequest, AuditLog, AutomationJob, Incident, utcnow
from app.services.audit import record


REAL_EXECUTORS = ("ansible", "powershell", "shell")
RUNNING_DETAIL = (
    "The application restarted while this job was running. The playbook was not started again."
)
QUEUED_DETAIL = (
    "The application restarted before this job started. The playbook was not started."
)


def reconcile_interrupted_jobs():
    """Mark real playbook jobs left queued or running by the previous process.

    Illustrated mock rows stay as they were. The playbook is not started again,
    and a job is never recorded as SUCCESS here.
    """
    try:
        rows = db.session.scalars(
            select(AutomationJob).where(
                AutomationJob.status.in_(("queued", "running")),
                AutomationJob.executor.in_(REAL_EXECUTORS),
            )
        ).all()
    except (OperationalError, ProgrammingError):
        db.session.rollback()
        return []
    if not rows:
        return []
    now = utcnow()
    for job in rows:
        detail = RUNNING_DETAIL if job.status == "running" else QUEUED_DETAIL
        job.status = "failed"
        job.final_status = "INTERRUPTED"
        job.reason = "application_restart"
        job.verification_result = "skipped"
        job.verification_detail = detail
        job.finished_at = now
        job.exit_code = None
        incident = db.session.get(Incident, job.incident_id) if job.incident_id else None
        if incident is not None and incident.status not in {"resolved", "closed"}:
            incident.manual_required = True
            incident.reason = "application_restart"
            from app.services.incidents import note_result, release_work

            if incident.status == "in_progress":
                release_work(incident, "execution_failed", detail, job_id=job.id)
            else:
                note_result(incident, "execution_failed", detail, job_id=job.id)
    db.session.commit()
    for job in rows:
        record(
            "job.interrupted",
            "automation_job",
            job.id,
            {
                "message": job.verification_detail,
                "result": "INTERRUPTED",
                "final_status": "INTERRUPTED",
                "reason": "application_restart",
                "action": job.action_key,
                "action_key": job.action_key,
                "incident_id": job.incident_id,
                "job_id": job.id,
                "playbook_executed": False,
                "execution_result": "NOT_RUN",
                "verification_result": "SKIPPED",
            },
            system=True,
        )
    return rows


def consistency_findings():
    """Return human-readable inconsistencies. An empty list means the checked rows agree."""
    findings = []
    jobs = db.session.scalars(select(AutomationJob)).all()
    incidents = {row.id: row for row in db.session.scalars(select(Incident)).all()}
    approvals = db.session.scalars(select(ApprovalRequest)).all()
    for job in jobs:
        if job.final_status == "SUCCESS" and job.verification_result != "passed":
            findings.append(f"Job {job.id} is SUCCESS without a passed verification.")
        if job.final_status == "SUCCESS" and job.status != "succeeded":
            findings.append(f"Job {job.id} is SUCCESS while its status is {job.status}.")
        if job.incident_id is not None and job.incident_id not in incidents:
            findings.append(f"Job {job.id} points at missing incident {job.incident_id}.")
        if job.incident_id is not None and job.server_id is not None:
            incident = incidents.get(job.incident_id)
            if incident is not None and incident.server_id != job.server_id:
                findings.append(f"Job {job.id} target does not match incident {incident.id}.")
    for incident in incidents.values():
        if incident.status == "resolved" and incident.reason not in {"success", "service restored"}:
            findings.append(f"Incident {incident.id} is resolved with reason {incident.reason}.")
        if incident.status == "resolved" and incident.verification_failed:
            findings.append(f"Incident {incident.id} is resolved while verification_failed is set.")
    for approval in approvals:
        if approval.status == "PENDING_APPROVAL" and approval.job_id is not None:
            findings.append(f"Approval {approval.id} is pending but already has job {approval.job_id}.")
        if approval.job_id is not None and db.session.get(AutomationJob, approval.job_id) is None:
            findings.append(f"Approval {approval.id} points at missing job {approval.job_id}.")
        if approval.incident_id is not None and approval.incident_id not in incidents:
            findings.append(f"Approval {approval.id} points at missing incident {approval.incident_id}.")
        if (
            approval.job_id is not None
            and approval.status in {"REJECTED", "APPROVAL_EXPIRED", "PENDING_APPROVAL"}
        ):
            findings.append(f"Approval {approval.id} is {approval.status} but job {approval.job_id} exists.")
    orphan_audits = db.session.scalars(
        select(AuditLog).where(AuditLog.resource_type == "automation_job", AuditLog.resource_id.is_not(None))
    ).all()
    job_ids = {str(job.id) for job in jobs}
    for entry in orphan_audits:
        if entry.resource_id not in job_ids and entry.action.startswith("job."):
            findings.append(f"Audit {entry.id} points at missing job {entry.resource_id}.")
    return findings
