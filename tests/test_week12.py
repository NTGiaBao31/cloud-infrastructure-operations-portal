import threading
from datetime import timedelta

from sqlalchemy import func, select

from app import create_app
from app.extensions import db
from app.executors.base import ExecutionResult
from app.executors.mock import MockExecutor
from app.models import Alert, ApprovalRequest, AuditLog, AutomationJob, Incident, Server, utcnow
from app.services.checklog import observe_hosts
from app.services.prometheus import IntegrationStatus
from app.services.recovery import consistency_findings
from app.services.remediation import maybe_remediate
from tests.conftest import login


def _server(name):
    return db.session.scalar(select(Server).where(Server.name == name))


def _firing(server, name, fingerprint):
    now = utcnow()
    alert = Alert(
        server_id=server.id,
        fingerprint=fingerprint,
        alert_name=name,
        severity="critical",
        status="firing",
        summary=name,
        starts_at=now,
        created_at=now,
    )
    db.session.add(alert)
    db.session.commit()
    return alert


def _enable(app):
    app.config["AUTO_REMEDIATION_ENABLED"] = True
    app.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 300
    app.config["AUTO_REMEDIATION_MAX_RETRIES"] = 1


def _restart(app):
    uri = app.config["SQLALCHEMY_DATABASE_URI"]
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    return create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": uri,
            "SECRET_KEY": "test-secret",
            "DEMO_USER_PASSWORD": "demo-pass",
            "AUTOMATION_EXECUTOR": "mock",
            "AUTO_REMEDIATION_ENABLED": False,
            "NOTIFY_ENABLED": False,
            "PROMETHEUS_BASE_URL": "http://127.0.0.1:9",
            "ALERTMANAGER_WEBHOOK_TOKEN": None,
        }
    )


def test_healthz_stays_available_when_the_database_answers(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_concurrent_alerts_create_one_incident_and_job_per_target(seeded):
    _enable(seeded)
    specs = [
        ("WEB01", "NginxDown", "fp-rel-web", "restart_nginx"),
        ("APP01", "container_down", "fp-rel-app", "restart_container"),
        ("WIN01", "WindowsExporterDown", "fp-rel-win", "restart_windows_exporter"),
    ]
    with seeded.app_context():
        ids = []
        for name, alert_name, fingerprint, _action in specs:
            ids.append((_firing(_server(name), alert_name, fingerprint).id, name, _action))

    errors = []

    def run(alert_id):
        try:
            with seeded.app_context():
                maybe_remediate(db.session.get(Alert, alert_id))
        except Exception as exc:
            errors.append(exc)
        finally:
            with seeded.app_context():
                db.session.remove()

    threads = [threading.Thread(target=run, args=(alert_id,)) for alert_id, _name, _action in ids]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(20)
    assert errors == []
    assert all(not thread.is_alive() for thread in threads)
    with seeded.app_context():
        for alert_id, name, action in ids:
            alert = db.session.get(Alert, alert_id)
            incident = db.session.scalar(
                select(Incident).where(Incident.server_id == alert.server_id, Incident.action_key == action)
            )
            jobs = db.session.scalars(
                select(AutomationJob).where(AutomationJob.alert_id == alert_id)
            ).all()
            assert incident is not None
            assert incident.server_id == alert.server_id
            assert len(jobs) == 1
            assert jobs[0].server_id == alert.server_id
            assert jobs[0].action_key == action
            assert jobs[0].incident_id == incident.id


def test_a_failed_job_does_not_change_another_targets_result(seeded, monkeypatch):
    _enable(seeded)
    original = MockExecutor.execute

    def execute(self, job, server, action):
        if server.name == "APP01":
            now = utcnow()
            return ExecutionResult(False, 1, "Mock executor simulated failure on APP01.", now, now)
        return original(self, job, server, action)

    monkeypatch.setattr(MockExecutor, "execute", execute)
    with seeded.app_context():
        web_id = _firing(_server("WEB01"), "NginxDown", "fp-rel-fail-web").id
        app_id = _firing(_server("APP01"), "container_down", "fp-rel-fail-app").id

    def run(alert_id):
        with seeded.app_context():
            maybe_remediate(db.session.get(Alert, alert_id))
            db.session.remove()

    threads = [threading.Thread(target=run, args=(alert_id,)) for alert_id in (web_id, app_id)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(20)
    with seeded.app_context():
        web = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == web_id))
        app_job = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == app_id))
        assert web.final_status == "SUCCESS"
        assert web.verification_result == "passed"
        assert app_job.final_status != "SUCCESS"
        assert app_job.status == "failed"
        assert db.session.get(Incident, web.incident_id).status == "resolved"
        assert db.session.get(Incident, app_job.incident_id).status != "resolved"


def test_alert_update_while_a_job_is_running_does_not_create_a_second_job(seeded, monkeypatch):
    _enable(seeded)
    entered = threading.Event()
    release = threading.Event()
    original = MockExecutor.execute

    def execute(self, job, server, action):
        entered.set()
        assert release.wait(5)
        return original(self, job, server, action)

    monkeypatch.setattr(MockExecutor, "execute", execute)
    with seeded.app_context():
        alert_id = _firing(_server("WEB01"), "NginxDown", "fp-rel-dup").id

    def run():
        with seeded.app_context():
            maybe_remediate(db.session.get(Alert, alert_id))
            db.session.remove()

    first = threading.Thread(target=run)
    second = threading.Thread(target=run)
    first.start()
    assert entered.wait(5)
    second.start()
    threading.Event().wait(0.3)
    with seeded.app_context():
        assert db.session.scalar(select(func.count()).select_from(AutomationJob).where(AutomationJob.alert_id == alert_id)) == 1
    release.set()
    first.join(5)
    second.join(5)
    with seeded.app_context():
        jobs = db.session.scalars(select(AutomationJob).where(AutomationJob.alert_id == alert_id)).all()
        assert len(jobs) == 1
        assert jobs[0].final_status == "SUCCESS"


def test_prometheus_failure_does_not_present_the_previous_sample_as_current(app, monkeypatch):
    app.config["LIVE_BOARD_CACHE"] = True
    from app.services.liveboard import _store, load_live_board, refresh_once

    with app.app_context():
        _store(
            {"availability": "100%", "cpu": "80%", "memory": "70%", "disk": "60%"},
            [{"name": "WEB01", "status": "Healthy", "cpu": "80%", "services": [{"name": "Nginx :80", "status": "UP"}], "exporter": "UP"}],
            IntegrationStatus(True, "ok"),
        )

        def boom(*_args, **_kwargs):
            raise RuntimeError("connection error")

        monkeypatch.setattr("app.services.liveboard.collect_metrics", boom)
        refresh_once(app, wait=True)
        metrics, hosts, status, _cached = load_live_board()
        assert status.available is False
        assert "connection error" in status.message
        assert metrics["cpu"] == "N/A"
        assert hosts
        assert all(host["status"] != "Healthy" for host in hosts)
        assert all(service["status"] != "UP" for host in hosts for service in host["services"])


def test_alertmanager_outage_is_recorded_and_alerts_resume(seeded, client, monkeypatch):
    with seeded.app_context():
        observe_hosts(
            [
                {
                    "name": "MON01",
                    "exporter": "UP",
                    "exporter_label": "Node Exporter :9100",
                    "services": [{"name": "Alertmanager :9093", "status": "DOWN"}],
                }
            ]
        )
        down = db.session.scalar(select(AuditLog).where(AuditLog.action == "alertmanager.unavailable"))
        assert down is not None
    response = client.post("/api/alerts/webhook", json={"alerts": "bad"})
    assert response.status_code == 400
    with seeded.app_context():
        kept = db.session.scalar(select(func.count()).select_from(Alert))

        def broken(_payload):
            raise RuntimeError("connection reset")

        monkeypatch.setattr("app.blueprints.webhooks.ingest_alertmanager_payload", broken)
    failed = client.post(
        "/api/alerts/webhook",
        json={"alerts": [{"status": "firing", "labels": {"alertname": "NginxDown", "instance": "192.168.10.11:9100"}}]},
    )
    assert failed.status_code == 503
    with seeded.app_context():
        assert db.session.scalar(select(func.count()).select_from(Alert)) == kept
        observe_hosts(
            [
                {
                    "name": "MON01",
                    "exporter": "UP",
                    "exporter_label": "Node Exporter :9100",
                    "services": [{"name": "Alertmanager :9093", "status": "UP"}],
                }
            ]
        )
        recovered = db.session.scalar(select(AuditLog).where(AuditLog.action == "alertmanager.recovered"))
        assert recovered is not None
    monkeypatch.undo()
    resumed = client.post(
        "/api/alerts/webhook",
        json={
            "alerts": [
                {
                    "status": "firing",
                    "labels": {
                        "alertname": "NginxDown",
                        "instance": "192.168.10.11:9100",
                        "severity": "critical",
                    },
                    "annotations": {"summary": "nginx"},
                    "startsAt": "2026-12-09T10:00:00.000Z",
                    "fingerprint": "am-rel-resume",
                }
            ]
        },
    )
    assert resumed.status_code == 202
    with seeded.app_context():
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "am-rel-resume"))
        assert alert is not None
        assert alert.status == "firing"
        assert alert.server.name == "WEB01"


def test_mon01_outage_blocks_execution_without_calling_the_playbook(seeded, monkeypatch):
    calls = []
    original = MockExecutor.execute

    def execute(self, job, server, action):
        calls.append(server.name)
        return original(self, job, server, action)

    monkeypatch.setattr(MockExecutor, "execute", execute)
    seeded.config["MANAGEMENT_CHECK"] = lambda _server: "SSH to MON01 failed"
    with seeded.app_context():
        server = _server("WEB01")
        from app.services.automation import dispatch, enqueue_job

        job = enqueue_job(
            server_id=server.id,
            action_key="restart_nginx",
            parameters={},
            trigger_source="auto",
        )
        dispatch(job.id)
        assert calls == []
        assert job.status == "failed"
        assert job.verification_result == "blocked"
        assert job.final_status != "SUCCESS"
        assert "MON01" in (job.block_reason or job.verification_detail or "")


def test_email_failure_does_not_drop_the_job_or_incident(seeded):
    _enable(seeded)

    def boom(_event, _fields, _recipients):
        raise RuntimeError("smtp down")

    seeded.config["NOTIFY_TRANSPORT"] = boom
    with seeded.app_context():
        alert = _firing(_server("WEB01"), "NginxDown", "fp-rel-mail")
        job = maybe_remediate(alert)
        assert job is not None
        assert job.final_status == "SUCCESS"
        incident = db.session.get(Incident, job.incident_id)
        assert incident.status == "resolved"
        assert db.session.get(AutomationJob, job.id) is not None


def test_idle_restart_keeps_saved_rows(app):
    with app.app_context():
        server = Server(
            name="LAB-IDLE",
            hostname="idle.lab",
            ip_address="192.168.10.50",
            environment="lab",
            provider="vmware",
            os_type="linux",
            status="online",
        )
        db.session.add(server)
        db.session.commit()
        server_id = server.id
    restarted = _restart(app)
    with restarted.app_context():
        found = db.session.get(Server, server_id)
        assert found is not None
        assert found.name == "LAB-IDLE"
        assert found.status == "online"


def test_open_incident_survives_restart(seeded):
    with seeded.app_context():
        server = _server("WEB01")
        incident = Incident(
            server_id=server.id,
            action_key="restart_nginx",
            status="open",
            remediation_type="auto",
            opened_at=utcnow(),
        )
        db.session.add(incident)
        db.session.commit()
        from app.services.incidents import add_event

        add_event(incident, "detected", "Service unavailable")
        db.session.commit()
        incident_id = incident.id
    restarted = _restart(seeded)
    with restarted.app_context():
        found = db.session.get(Incident, incident_id)
        assert found.status == "open"
        assert found.action_key == "restart_nginx"
        events = db.session.scalars(select(AuditLog).where(AuditLog.id == -1)).all()
        from app.models import IncidentEvent

        timeline = db.session.scalars(
            select(IncidentEvent).where(IncidentEvent.incident_id == incident_id)
        ).all()
        assert len(timeline) == 1
        assert timeline[0].message == "Service unavailable"
        assert events == []


def test_pending_approval_survives_restart_and_expires_on_its_clock(seeded, monkeypatch):
    now = utcnow()
    with seeded.app_context():
        server = _server("AZURE01")
        pending = ApprovalRequest(
            server_id=server.id,
            action_key="reboot_server",
            service="Host",
            risk="HIGH",
            parameters_json="{}",
            status="PENDING_APPROVAL",
            requester_name="admin",
            requester_role="admin",
            final_status="PENDING_APPROVAL",
            execution_result="NOT_RUN",
            verification_result="NOT_RUN",
            requested_at=now,
            expires_at=now + timedelta(minutes=5),
        )
        expired = ApprovalRequest(
            server_id=server.id,
            action_key="restart_docker_service",
            service="Docker",
            risk="MEDIUM",
            parameters_json="{}",
            status="PENDING_APPROVAL",
            requester_name="admin",
            requester_role="admin",
            final_status="PENDING_APPROVAL",
            execution_result="NOT_RUN",
            verification_result="NOT_RUN",
            requested_at=now - timedelta(minutes=10),
            expires_at=now - timedelta(minutes=5),
        )
        db.session.add_all([pending, expired])
        db.session.commit()
        pending_id = pending.id
        expired_id = expired.id
    restarted = _restart(seeded)
    client = restarted.test_client()
    login(client, "admin")
    page = client.get("/automation/approvals")
    assert page.status_code == 200
    with restarted.app_context():
        still = db.session.get(ApprovalRequest, pending_id)
        done = db.session.get(ApprovalRequest, expired_id)
        assert still.status == "PENDING_APPROVAL"
        assert still.job_id is None
        assert done.status == "APPROVAL_EXPIRED"
        assert done.job_id is None
        assert done.execution_result == "NOT_RUN"
        jobs = db.session.scalar(
            select(func.count()).select_from(AutomationJob).where(AutomationJob.action_key == "reboot_server")
        )
        assert jobs == 0


def test_restart_during_execution_does_not_mark_success_or_run_again(seeded, monkeypatch):
    calls = []
    monkeypatch.setattr(MockExecutor, "execute", lambda self, job, server, action: calls.append(job.id))
    with seeded.app_context():
        server = _server("AZURE01")
        incident = Incident(
            server_id=server.id,
            action_key="reboot_server",
            status="in_progress",
            remediation_type="manual",
            opened_at=utcnow(),
        )
        db.session.add(incident)
        db.session.commit()
        job = AutomationJob(
            server_id=server.id,
            incident_id=incident.id,
            trigger_source="manual",
            executor="ansible",
            action_key="reboot_server",
            status="running",
            started_at=utcnow(),
        )
        illustrated = AutomationJob(
            server_id=server.id,
            trigger_source="manual",
            executor="mock",
            action_key="restart_nginx",
            status="running",
            started_at=utcnow(),
        )
        db.session.add_all([job, illustrated])
        db.session.commit()
        job_id = job.id
        illustrated_id = illustrated.id
        incident_id = incident.id
    restarted = _restart(seeded)
    assert calls == []
    with restarted.app_context():
        found = db.session.get(AutomationJob, job_id)
        incident = db.session.get(Incident, incident_id)
        assert found.status == "failed"
        assert found.final_status == "INTERRUPTED"
        assert found.exit_code is None
        assert found.verification_result == "skipped"
        assert "not started again" in found.verification_detail
        assert incident.status != "resolved"
        assert incident.reason == "application_restart"
        illustrated = db.session.get(AutomationJob, illustrated_id)
        assert illustrated.status == "running"
        assert illustrated.final_status != "INTERRUPTED"
        audit = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "job.interrupted", AuditLog.resource_id == str(job_id))
        )
        assert audit is not None


def test_finished_job_incident_and_audit_survive_restart(seeded):
    with seeded.app_context():
        server = _server("WEB01")
        incident = Incident(
            server_id=server.id,
            action_key="restart_nginx",
            status="resolved",
            reason="success",
            remediation_type="auto",
            opened_at=utcnow(),
            resolved_at=utcnow(),
        )
        db.session.add(incident)
        db.session.commit()
        job = AutomationJob(
            server_id=server.id,
            incident_id=incident.id,
            trigger_source="auto",
            executor="mock",
            action_key="restart_nginx",
            status="succeeded",
            final_status="SUCCESS",
            verification_result="passed",
            exit_code=0,
            finished_at=utcnow(),
        )
        db.session.add(job)
        db.session.commit()
        from app.services.audit import record

        record("job.result", "automation_job", job.id, {"result": "SUCCESS", "message": "kept"}, system=True)
        job_id = job.id
        incident_id = incident.id
    restarted = _restart(seeded)
    with restarted.app_context():
        found = db.session.get(AutomationJob, job_id)
        incident = db.session.get(Incident, incident_id)
        assert found.final_status == "SUCCESS"
        assert found.verification_result == "passed"
        assert incident.status == "resolved"
        assert incident.reason == "success"
        audit = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "job.result", AuditLog.resource_id == str(job_id))
        )
        assert audit is not None


def test_consistency_rejects_success_without_verification(app):
    with app.app_context():
        server = Server(
            name="LAB-CON",
            hostname="con.lab",
            ip_address="192.168.10.51",
            environment="lab",
            provider="vmware",
            os_type="linux",
            status="online",
        )
        db.session.add(server)
        db.session.commit()
        incident = Incident(
            server_id=server.id,
            action_key="restart_nginx",
            status="open",
            opened_at=utcnow(),
        )
        db.session.add(incident)
        db.session.commit()
        job = AutomationJob(
            server_id=server.id,
            incident_id=incident.id,
            trigger_source="auto",
            executor="mock",
            action_key="restart_nginx",
            status="failed",
            final_status="VERIFICATION_FAILED",
            verification_result="failed",
            exit_code=0,
        )
        db.session.add(job)
        db.session.commit()
        assert consistency_findings() == []
        job.final_status = "SUCCESS"
        db.session.commit()
        assert any("SUCCESS" in item for item in consistency_findings())
