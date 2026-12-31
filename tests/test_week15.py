"""Week 15: separation of duties, webhook token, approval timeout, maintenance."""

from datetime import timedelta

from sqlalchemy import func, select

from app.extensions import db
from app.models import Alert, ApprovalRequest, AuditLog, AutomationJob, Incident, Server, User, utcnow
from app.services.approval import expire_pending
from tests.conftest import login, post_csrf, post_webhook


def _server(name):
    return db.session.scalar(select(Server).where(Server.name == name))


def _jobs():
    return db.session.scalar(select(func.count()).select_from(AutomationJob))


def _post_action(client, server_id, action, service):
    return post_csrf(
        client,
        "/automation/jobs",
        {
            "server_id": str(server_id),
            "action_key": action,
            "service": service,
            "mode": "MANUAL",
            "simulate": "success",
            "submit": "Trigger remediation",
        },
        page="/automation/",
    )


def _approval_id(response):
    location = response.headers["Location"]
    assert "/approvals/" in location
    return int(location.rstrip("/").rsplit("/", 1)[-1])


def _webhook_payload(fingerprint="am-week15"):
    return {
        "alerts": [
            {
                "status": "firing",
                "labels": {
                    "alertname": "InstanceDown",
                    "instance": "192.168.10.11:9100",
                    "job": "node",
                    "severity": "critical",
                },
                "annotations": {"summary": "WEB01 exporter is down"},
                "startsAt": "2026-12-31T10:00:00.000Z",
                "fingerprint": fingerprint,
            }
        ]
    }


def test_admin_cannot_approve_own_request(seeded, client, monkeypatch):
    calls = {"count": 0}
    monkeypatch.setattr(
        "app.executors.mock.MockExecutor.execute",
        lambda self, job, server, action: calls.__setitem__("count", calls["count"] + 1),
    )
    login(client, "admin")
    with seeded.app_context():
        server_id = _server("APP01").id
        before = _jobs()
    approval_id = _approval_id(_post_action(client, server_id, "restart_docker_service", "Docker"))
    page = client.get(f"/automation/approvals/{approval_id}")
    assert b"approve-button" not in page.data
    assert b"You cannot approve or reject your own request" in page.data
    denied = post_csrf(
        client,
        f"/automation/approvals/{approval_id}/approve",
        {},
        page=f"/automation/approvals/{approval_id}",
    )
    assert denied.status_code == 403
    assert calls["count"] == 0
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        assert approval.status == "PENDING_APPROVAL"
        assert approval.job_id is None
        assert _jobs() == before
        audit = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "permission.denied",
                AuditLog.resource_id == str(approval_id),
            )
        )
        assert audit is not None
        assert "Self-approval is not allowed" in audit.details_json


def test_second_admin_can_approve_another_admins_request(seeded, client, monkeypatch):
    calls = {"count": 0}

    def execute(self, job, server, action):
        from app.executors.base import ExecutionResult

        calls["count"] += 1
        return ExecutionResult(True, 0, "docker restarted", utcnow(), utcnow())

    monkeypatch.setattr("app.executors.mock.MockExecutor.execute", execute)
    login(client, "admin")
    with seeded.app_context():
        server_id = _server("APP01").id
    approval_id = _approval_id(_post_action(client, server_id, "restart_docker_service", "Docker"))
    post_csrf(client, "/logout", {}, page="/dashboard")
    login(client, "admin2")
    page = client.get(f"/automation/approvals/{approval_id}")
    assert b"approve-button" in page.data
    approved = post_csrf(
        client,
        f"/automation/approvals/{approval_id}/approve",
        {},
        page=f"/automation/approvals/{approval_id}",
    )
    assert approved.status_code == 302
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        admin2 = db.session.scalar(select(User).where(User.username == "admin2"))
        assert approval.status == "APPROVED"
        assert approval.approver_id == admin2.id
        assert approval.job_id is not None


def test_operator_medium_request_can_be_approved_by_admin(seeded, client, monkeypatch):
    def execute(self, job, server, action):
        from app.executors.base import ExecutionResult

        return ExecutionResult(True, 0, "docker restarted", utcnow(), utcnow())

    monkeypatch.setattr("app.executors.mock.MockExecutor.execute", execute)
    login(client, "operator")
    with seeded.app_context():
        server_id = _server("APP01").id
    approval_id = _approval_id(_post_action(client, server_id, "restart_docker_service", "Docker"))
    post_csrf(client, "/logout", {}, page="/dashboard")
    login(client, "admin")
    approved = post_csrf(
        client,
        f"/automation/approvals/{approval_id}/approve",
        {},
        page=f"/automation/approvals/{approval_id}",
    )
    assert approved.status_code == 302
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        assert approval.status == "APPROVED"
        assert approval.requester_role == "operator"
        assert approval.job_id is not None


def test_operator_cannot_create_high_request(seeded, client):
    login(client, "operator")
    with seeded.app_context():
        server_id = _server("AZURE01").id
        before = db.session.scalar(select(func.count()).select_from(ApprovalRequest))
    denied = _post_action(client, server_id, "reboot_server", "Host")
    assert denied.status_code == 403
    with seeded.app_context():
        assert db.session.scalar(select(func.count()).select_from(ApprovalRequest)) == before


def test_viewer_cannot_approve(seeded, client):
    login(client, "operator")
    with seeded.app_context():
        server_id = _server("APP01").id
    approval_id = _approval_id(_post_action(client, server_id, "restart_docker_service", "Docker"))
    post_csrf(client, "/logout", {}, page="/dashboard")
    login(client, "viewer")
    denied = post_csrf(
        client,
        f"/automation/approvals/{approval_id}/approve",
        {},
        page="/automation/approvals",
    )
    assert denied.status_code == 403
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        assert approval.status == "PENDING_APPROVAL"
        assert approval.job_id is None


def test_webhook_without_token_is_rejected(seeded, client):
    with seeded.app_context():
        before_alerts = db.session.scalar(select(func.count()).select_from(Alert))
        before_incidents = db.session.scalar(select(func.count()).select_from(Incident))
        before_jobs = _jobs()
    response = post_webhook(client, _webhook_payload("am-no-token"), token=None)
    assert response.status_code == 401
    with seeded.app_context():
        assert db.session.scalar(select(func.count()).select_from(Alert)) == before_alerts
        assert db.session.scalar(select(func.count()).select_from(Incident)) == before_incidents
        assert _jobs() == before_jobs


def test_webhook_with_invalid_token_is_rejected(seeded, client):
    with seeded.app_context():
        before_alerts = db.session.scalar(select(func.count()).select_from(Alert))
        before_jobs = _jobs()
    response = post_webhook(client, _webhook_payload("am-bad-token"), token="wrong-token")
    assert response.status_code == 401
    with seeded.app_context():
        assert db.session.scalar(select(func.count()).select_from(Alert)) == before_alerts
        assert _jobs() == before_jobs
        assert db.session.scalar(select(Alert).where(Alert.fingerprint == "am-bad-token")) is None


def test_webhook_with_valid_token_is_accepted(seeded, client):
    response = post_webhook(client, _webhook_payload("am-good-token"))
    assert response.status_code == 202
    with seeded.app_context():
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "am-good-token"))
        assert alert is not None
        assert alert.status == "firing"


def test_webhook_is_rejected_when_server_token_is_not_configured(seeded, client):
    seeded.config["ALERTMANAGER_WEBHOOK_TOKEN"] = None
    with seeded.app_context():
        before_alerts = db.session.scalar(select(func.count()).select_from(Alert))
        before_jobs = _jobs()
    response = post_webhook(client, _webhook_payload("am-unconfigured"), token="test-webhook-token")
    assert response.status_code == 401
    with seeded.app_context():
        assert db.session.scalar(select(func.count()).select_from(Alert)) == before_alerts
        assert _jobs() == before_jobs


def test_expired_request_cannot_be_approved_and_creates_no_job(seeded, client, monkeypatch):
    monkeypatch.setattr(
        "app.executors.mock.MockExecutor.execute",
        lambda self, job, server, action: (_ for _ in ()).throw(AssertionError("expired request must not run")),
    )
    login(client, "operator")
    with seeded.app_context():
        server_id = _server("APP01").id
        before = _jobs()
    approval_id = _approval_id(_post_action(client, server_id, "restart_docker_service", "Docker"))
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        approval.expires_at = utcnow() - timedelta(minutes=1)
        db.session.commit()
        expire_pending()
        approval = db.session.get(ApprovalRequest, approval_id)
        assert approval.status == "APPROVAL_EXPIRED"
        assert approval.decision_at is not None
        assert approval.expires_at is not None
        assert approval.job_id is None
    post_csrf(client, "/logout", {}, page="/dashboard")
    login(client, "admin")
    denied = post_csrf(
        client,
        f"/automation/approvals/{approval_id}/approve",
        {},
        page="/automation/approvals",
    )
    assert denied.status_code == 403
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        assert approval.status == "APPROVAL_EXPIRED"
        assert approval.job_id is None
        assert _jobs() == before
        audit = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "approval.expired",
                AuditLog.resource_id == str(approval_id),
            )
        )
        assert audit is not None


def test_healthz_stays_ok_when_expiry_sweep_fails(client, monkeypatch):
    monkeypatch.setattr(
        "app.services.approval.expire_pending",
        lambda: (_ for _ in ()).throw(RuntimeError("approval table is not ready")),
    )
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.get_json()["database"] == "ok"


def test_healthz_expires_pending_requests_without_opening_the_approval_page(seeded, client):
    login(client, "operator")
    with seeded.app_context():
        server_id = _server("APP01").id
    approval_id = _approval_id(_post_action(client, server_id, "restart_docker_service", "Docker"))
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        approval.expires_at = utcnow() - timedelta(seconds=5)
        db.session.commit()
        assert db.session.get(ApprovalRequest, approval_id).status == "PENDING_APPROVAL"
    health = client.get("/healthz")
    assert health.status_code == 200
    with seeded.app_context():
        approval = db.session.get(ApprovalRequest, approval_id)
        assert approval.status == "APPROVAL_EXPIRED"
        assert approval.job_id is None


def test_maintenance_skips_auto_and_keeps_the_alert(seeded):
    from app.services.alert_sync import sync_alerts
    from tests.test_auto_remediation import FakePrometheus, _alert, _enable

    _enable(seeded)
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "WEB01"))
        server.status = "maintenance"
        db.session.commit()
        before = _jobs()
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-week15-maint", "192.168.10.11:9100")]))
        assert _jobs() == before
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-week15-maint"))
        skipped = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "auto_remediation.skipped",
                AuditLog.resource_id == str(alert.id),
            )
        )
        assert alert.status == "firing"
        assert skipped is not None
        assert "maintenance" in skipped.details_json
