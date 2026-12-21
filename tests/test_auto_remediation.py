import threading
from datetime import datetime, timezone

from sqlalchemy import func, select

from app.extensions import db
from app.models import Alert, ApprovalRequest, AuditLog, AutomationJob, Incident, Server
from app.services.alert_sync import sync_alerts
from app.services.automation import enqueue_job
from app.services.prometheus import PrometheusAlert
from app.services.remediation import maybe_remediate, schedule_auto_remediation
from tests.conftest import csrf_from, login
from tests.test_alert_sync import FakePrometheus


def _alert(name, fingerprint, instance):
    return PrometheusAlert(
        fingerprint=fingerprint,
        alert_name=name,
        severity="critical",
        category="availability",
        summary=name,
        description="detail",
        state="firing",
        starts_at=datetime(2026, 11, 2, 12, tzinfo=timezone.utc),
        labels={"instance": instance, "alertname": name},
        instance=instance,
    )


def _enable(app):
    app.config["AUTO_REMEDIATION_ENABLED"] = True
    app.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 300
    app.config["AUTO_REMEDIATION_MAX_RETRIES"] = 1


def test_auto_maps_each_allow_listed_host(seeded):
    _enable(seeded)
    cases = [
        ("NginxDown", "fp-web", "192.168.10.11:9100", "restart_nginx"),
        ("container_down", "fp-app", "192.168.10.12:9100", "restart_container"),
        ("WindowsExporterDown", "fp-win", "192.168.10.13:9182", "restart_windows_exporter"),
    ]
    with seeded.app_context():
        for name, fingerprint, instance, action in cases:
            result = sync_alerts(FakePrometheus([_alert(name, fingerprint, instance)]))
            alert = db.session.scalar(select(Alert).where(Alert.fingerprint == fingerprint))
            job = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == alert.id))
            assert result.remediated == 1
            assert job.action_key == action
            assert job.trigger_source == "auto"
            assert job.status == "succeeded"
            assert job.verification_result == "passed"
            started = db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "auto_remediation.started",
                    AuditLog.resource_id == str(job.id),
                )
            )
            assert started is not None


def test_repeat_firing_during_cooldown_does_not_create_a_job(seeded):
    _enable(seeded)
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-cool", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-cool"))
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        assert maybe_remediate(alert) is None
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        skipped = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
        )
        assert skipped is not None
        assert "Cooldown" in skipped.details_json


def test_queued_action_blocks_a_duplicate_auto_job(seeded):
    _enable(seeded)
    with seeded.app_context():
        seeded.config["AUTO_REMEDIATION_ENABLED"] = False
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-dup", "192.168.10.11:9100")]))
        seeded.config["AUTO_REMEDIATION_ENABLED"] = True
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-dup"))
        server = db.session.get(Server, alert.server_id)
        enqueue_job(
            server_id=server.id,
            action_key="restart_nginx",
            parameters={},
            trigger_source="manual",
            alert_id=alert.id,
        )
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        assert maybe_remediate(alert) is None
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        skipped = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
        )
        assert "Skipped because duplicate job already exists" in skipped.details_json
        assert "already queued or running" in skipped.details_json


def test_management_down_blocks_without_a_playbook(seeded):
    _enable(seeded)
    seeded.config["MANAGEMENT_CHECK"] = lambda server: "WEB01 management channel SSH :22 is down"
    with seeded.app_context():
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-down", "192.168.10.11:9100")]))
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-down"))
        actions = {
            row.action
            for row in db.session.scalars(select(AuditLog).where(AuditLog.resource_id == str(alert.id))).all()
        }
        assert "auto_remediation.blocked" in actions
        assert "manual_intervention.required" in actions
        assert "auto_remediation.started" not in actions


def test_verification_failure_does_not_retry(seeded):
    _enable(seeded)
    seeded.config["RECOVERY_CHECK"] = lambda server, action: (False, "App :8080 is down.")
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-verify", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-verify"))
        jobs = db.session.scalars(
            select(AutomationJob).where(AutomationJob.alert_id == alert.id).order_by(AutomationJob.id)
        ).all()
        assert len(jobs) == 1
        assert jobs[0].exit_code == 0
        assert jobs[0].status == "failed"
        assert jobs[0].verification_result == "failed"
        assert maybe_remediate(alert) is None
        assert db.session.scalar(select(func.count()).select_from(AutomationJob).where(AutomationJob.alert_id == alert.id)) == 1
        manual = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "manual_intervention.required",
                AuditLog.resource_id == str(alert.id),
            )
        )
        assert manual is not None
        assert "verification failed" in manual.details_json
        assert "MANUAL_REQUIRED" in manual.details_json


def test_execution_failure_retries_once_then_asks_for_manual(seeded, monkeypatch):
    _enable(seeded)

    def fail(self, job, server, action):
        from app.executors.base import ExecutionResult
        from app.models import utcnow

        now = utcnow()
        return ExecutionResult(False, 2, "command failed", now, now)

    monkeypatch.setattr("app.executors.mock.MockExecutor.execute", fail)
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-exec", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-exec"))
        jobs = db.session.scalars(
            select(AutomationJob).where(AutomationJob.alert_id == alert.id).order_by(AutomationJob.id)
        ).all()
        assert len(jobs) == 2
        assert jobs[0].verification_result == "skipped"
        assert jobs[0].exit_code == 2
        assert jobs[1].retry_of_job_id == jobs[0].id
        assert jobs[1].verification_result == "skipped"
        assert maybe_remediate(alert) is None
        manual = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "manual_intervention.required",
                AuditLog.resource_id == str(alert.id),
            )
        )
        assert "retry limit" in manual.details_json
        assert "MANUAL_REQUIRED" in manual.details_json


def test_capacity_alert_stays_diagnostic(seeded):
    _enable(seeded)
    with seeded.app_context():
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        sync_alerts(FakePrometheus([_alert("disk_high", "fp-disk", "192.168.10.11:9100")]))
        sync_alerts(FakePrometheus([_alert("cpu_high", "fp-cpu", "192.168.10.12:9100")]))
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-disk"))
        skipped = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
        )
        assert "diagnostic" in skipped.details_json
        assert (
            db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "manual_intervention.required",
                    AuditLog.resource_id == str(alert.id),
                )
            )
            is None
        )


def test_unknown_action_does_not_auto_run(seeded):
    _enable(seeded)
    with seeded.app_context():
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        sync_alerts(FakePrometheus([_alert("certificate_expired", "fp-unknown", "192.168.10.11:9100")]))
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-unknown"))
        manual = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "manual_intervention.required",
                AuditLog.resource_id == str(alert.id),
            )
        )
        assert "manual investigation" in manual.details_json
        incident = db.session.scalar(select(Incident).where(Incident.alert_id == alert.id))
        assert incident.action_key == "investigate"
        assert incident.status == "open"


def test_maintenance_still_stores_the_alert_and_skips_auto(seeded):
    _enable(seeded)
    seeded.config["MANAGEMENT_CHECK"] = lambda server: "WEB01 management channel SSH :22 is down"
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "WEB01"))
        server.status = "maintenance"
        db.session.commit()
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-maint", "192.168.10.11:9100")]))
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-maint"))
        assert alert.status == "firing"
        skipped = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
        )
        assert "maintenance" in skipped.details_json
        assert "auto_remediation.blocked" not in {
            row.action for row in db.session.scalars(select(AuditLog).where(AuditLog.resource_id == str(alert.id)))
        }
        assert db.session.get(Server, server.id).status == "maintenance"


def test_capacity_alert_stays_diagnostic_when_ssh_is_down(seeded):
    _enable(seeded)
    seeded.config["MANAGEMENT_CHECK"] = lambda server: "WEB01 management channel SSH :22 is down"
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("memory_high", "fp-mem", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-mem"))
        skipped = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
        )
        assert "diagnostic" in skipped.details_json


def test_cooldown_is_reported_before_a_duplicate(seeded):
    _enable(seeded)
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-order", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-order"))
        server = db.session.get(Server, alert.server_id)
        enqueue_job(
            server_id=server.id,
            action_key="restart_nginx",
            parameters={},
            trigger_source="manual",
            alert_id=alert.id,
        )
        assert maybe_remediate(alert) is None
        skipped = db.session.scalar(
            select(AuditLog)
            .where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
            .order_by(AuditLog.id.desc())
        )
        assert "Cooldown" in skipped.details_json


def test_live_probe_keeps_maintenance(seeded):
    from app.services.metrics import _apply_live_status

    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "WEB01"))
        server.status = "maintenance"
        db.session.commit()
        _apply_live_status([{"name": "WEB01", "status": "Degraded"}])
        db.session.refresh(server)
        assert server.status == "maintenance"
        assert server.last_seen_at is not None


def test_risky_actions_are_rejected():
    from app.services.automation import AutomationRejected, validate_parameters

    for key in ("reboot", "kill_process", "disk_cleanup", "delete_file", "network_change"):
        try:
            validate_parameters(key, {})
        except AutomationRejected as exc:
            assert "diagnostic only" in str(exc)
        else:
            raise AssertionError(key)


def test_dashboard_considers_a_firing_alert_again(seeded, monkeypatch):
    seeded.config["AUTO_REMEDIATION_ENABLED"] = False
    done = threading.Event()
    seen = []

    def fake(alert):
        seen.append(alert.id)
        done.set()
        return None

    monkeypatch.setattr("app.services.remediation.maybe_remediate", fake)
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-again", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-again"))
        seeded.config["AUTO_REMEDIATION_ENABLED"] = True
        schedule_auto_remediation([alert])
        assert done.wait(2)
        assert seen == [alert.id]


def test_old_blocked_retry_does_not_consume_a_new_failure(seeded):
    from app.models import Incident

    _enable(seeded)
    seeded.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 0
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-fresh", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-fresh"))
        succeeded = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == alert.id))
        blocked = enqueue_job(
            server_id=succeeded.server_id,
            action_key="restart_nginx",
            parameters={},
            trigger_source="remediation",
            alert_id=alert.id,
            retry_of_job_id=succeeded.id,
        )
        blocked.status = "failed"
        blocked.verification_result = "blocked"
        failed = enqueue_job(
            server_id=succeeded.server_id,
            action_key="restart_nginx",
            parameters={},
            trigger_source="auto",
            alert_id=alert.id,
        )
        failed.status = "failed"
        failed.verification_result = "skipped"
        failed.verification_detail = "Playbook failed before verification."
        db.session.commit()
        retried = maybe_remediate(alert)
        assert retried is not None
        assert retried.retry_of_job_id is None
        assert retried.attempt == 1
        assert retried.id != blocked.id
        assert retried.id != failed.id
        incident = db.session.get(Incident, retried.incident_id)
        assert incident.retry_count == 0
        assert incident.manual_required is False


def test_new_incident_starts_at_zero_after_manual_required(seeded, monkeypatch):
    from app.executors.base import ExecutionResult
    from app.models import utcnow

    _enable(seeded)
    seeded.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 0

    def fail(self, job, server, action):
        now = utcnow()
        return ExecutionResult(False, 2, "command failed", now, now)

    monkeypatch.setattr("app.executors.mock.MockExecutor.execute", fail)
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-reset", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-reset"))
        first = db.session.scalar(
            select(Incident).where(
                Incident.alert_id == alert.id,
                Incident.status.in_(("open", "in_progress")),
            )
        )
        assert first.status == "open"
        assert first.retry_count == 1
        assert first.reason == "retry_limit"
        assert first.manual_required is True
        assert maybe_remediate(alert) is None

        seeded.config["AUTOMATION_EXECUTOR"] = "ansible"
        seeded.config["RECOVERY_CHECK"] = lambda server, action: (True, "Nginx :80 is up (20 ms).")
        assert maybe_remediate(alert) is None
        db.session.refresh(first)
        assert first.status == "resolved"

        seeded.config["AUTOMATION_EXECUTOR"] = "mock"
        seeded.config.pop("RECOVERY_CHECK", None)

        def ok(self, job, server, action):
            now = utcnow()
            return ExecutionResult(True, 0, "restarted", now, now)

        monkeypatch.setattr("app.executors.mock.MockExecutor.execute", ok)
        fresh = maybe_remediate(alert)
        assert fresh is not None
        assert fresh.attempt == 1
        assert fresh.retry_of_job_id is None
        assert fresh.final_status == "SUCCESS"
        assert fresh.incident_id != first.id
        second = db.session.get(Incident, fresh.incident_id)
        assert second.retry_count == 0
        assert second.manual_required is False
        assert second.verification_failed is False
        assert second.blocked is False
        assert second.status == "resolved"


def test_healthy_service_is_not_marked_manual(seeded):
    _enable(seeded)
    seeded.config["AUTOMATION_EXECUTOR"] = "ansible"
    seeded.config["RECOVERY_CHECK"] = lambda server, action: (True, "Nginx :80 is up (20 ms).")
    with seeded.app_context():
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-up", "192.168.10.11:9100")]))
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-up"))
        skipped = db.session.scalar(
            select(AuditLog).where(AuditLog.action == "auto_remediation.skipped", AuditLog.resource_id == str(alert.id))
        )
        assert "service is up" in skipped.details_json
        manual = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "manual_intervention.required",
                AuditLog.resource_id == str(alert.id),
            )
        )
        assert manual is None


def test_operator_click_stays_manual(seeded, client):
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-manual", "192.168.10.11:9100")]))
        alert_id = db.session.scalar(select(Alert.id).where(Alert.fingerprint == "fp-manual"))
    login(client, "operator")
    with seeded.app_context():
        server = db.session.get(Server, db.session.get(Alert, alert_id).server_id)
        server.status = "warning"
        db.session.commit()
    token = csrf_from(client.get("/alerts/"))
    response = client.post(f"/alerts/{alert_id}/remediate", data={"csrf_token": token})
    assert response.status_code == 302
    assert "/automation/jobs/" in response.headers.get("Location", "")
    with seeded.app_context():
        job = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == alert_id))
        assert job.trigger_source == "manual"
        assert job.status == "succeeded"


_TARGETS = (
    ("NginxDown", "192.168.10.11:9100", "restart_nginx", "WEB01"),
    ("container_down", "192.168.10.12:9100", "restart_container", "APP01"),
    ("WindowsExporterDown", "192.168.10.13:9182", "restart_windows_exporter", "WIN01"),
    ("NginxDown", "AZURE01:9100", "restart_nginx", "AZURE01"),
)


def test_production_playbooks_stay_on_the_lab_targets():
    from app.executors.actions import ACTIONS, playbook_for

    assert playbook_for("WEB01", "restart_nginx") == "~/ansible/playbooks/restart-nginx.yml"
    assert playbook_for("AZURE01", "restart_nginx") == "~/ansible/playbooks/restart-azure-nginx.yml"
    assert ACTIONS["restart_nginx"].playbook == "~/ansible/playbooks/restart-nginx.yml"
    assert ACTIONS["restart_container"].playbook == "~/ansible/playbooks/restart-app-container.yml"
    assert ACTIONS["restart_windows_exporter"].playbook == "~/ansible/playbooks/restart-windows-exporter.yml"
    assert ACTIONS["restart_nginx"].risk == "low"
    assert ACTIONS["restart_container"].risk == "low"
    assert ACTIONS["restart_windows_exporter"].risk == "low"
    assert ACTIONS["restart_docker_service"].risk == "medium"
    assert ACTIONS["restart_docker_service"].playbook == "~/ansible/playbooks/restart-docker-service.yml"
    assert ACTIONS["reboot_server"].risk == "high"
    assert ACTIONS["reboot_server"].playbook == "~/ansible/playbooks/reboot-azure01.yml"
    assert playbook_for("APP01", "restart_docker_service") == "~/ansible/playbooks/restart-docker-service.yml"
    assert playbook_for("AZURE01", "reboot_server") == "~/ansible/playbooks/reboot-azure01.yml"


def test_each_target_auto_success_records_the_audit(seeded):
    from app.presentation import job_outcome_label

    from app.services.inventory_sync import sync_inventory

    _enable(seeded)
    with seeded.app_context():
        sync_inventory()
        for name, instance, action, host in _TARGETS:
            sync_alerts(FakePrometheus([_alert(name, f"fp-ok-{host}", instance)]))
            alert = db.session.scalar(select(Alert).where(Alert.fingerprint == f"fp-ok-{host}"))
            job = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == alert.id))
            assert job is not None, (host, None if alert is None else alert.server_id, None if alert is None else alert.alert_name)
            assert job.action_key == action
            assert job.trigger_source == "auto"
            assert job_outcome_label(job) == "SUCCESS"
            verified = db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "auto_remediation.verified",
                    AuditLog.resource_id == str(job.id),
                )
            )
            assert f'"target": "{host}"' in verified.details_json
            assert f'"action": "{action}"' in verified.details_json
            assert '"trigger": "auto"' in verified.details_json
            assert '"result": "SUCCESS"' in verified.details_json


def test_each_target_execution_failure_ends_manual(seeded, monkeypatch):
    from app.executors.base import ExecutionResult
    from app.models import utcnow
    from app.presentation import job_outcome_label
    from app.services.inventory_sync import sync_inventory

    _enable(seeded)

    def fail(self, job, server, action):
        now = utcnow()
        return ExecutionResult(False, 2, "command failed", now, now)

    monkeypatch.setattr("app.executors.mock.MockExecutor.execute", fail)
    with seeded.app_context():
        sync_inventory()
        for name, instance, action, host in _TARGETS:
            sync_alerts(FakePrometheus([_alert(name, f"fp-exec-{host}", instance)]))
            alert = db.session.scalar(select(Alert).where(Alert.fingerprint == f"fp-exec-{host}"))
            jobs = db.session.scalars(
                select(AutomationJob).where(AutomationJob.alert_id == alert.id).order_by(AutomationJob.id)
            ).all()
            assert len(jobs) == 2
            assert jobs[0].incident_id == jobs[1].incident_id
            assert jobs[0].attempt == 1
            assert jobs[0].final_status == "EXECUTION_FAILED"
            assert jobs[1].attempt == 2
            assert jobs[1].retry_of_job_id == jobs[0].id
            assert jobs[1].action_key == action
            assert jobs[1].reason == "retry_limit"
            assert job_outcome_label(jobs[1]) == "MANUAL_REQUIRED"
            incident = db.session.get(Incident, jobs[1].incident_id)
            assert incident.retry_count == 1
            assert incident.manual_required is True
            assert maybe_remediate(alert) is None


def test_each_target_blocks_before_the_playbook(seeded):
    _enable(seeded)
    seeded.config["MANAGEMENT_CHECK"] = lambda server: f"{server.name} management channel is down"
    with seeded.app_context():
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        for name, instance, _action, host in _TARGETS:
            sync_alerts(FakePrometheus([_alert(name, f"fp-block-{host}", instance)]))
            alert = db.session.scalar(select(Alert).where(Alert.fingerprint == f"fp-block-{host}"))
            actions = {
                row.action
                for row in db.session.scalars(select(AuditLog).where(AuditLog.resource_id == str(alert.id))).all()
            }
            assert "auto_remediation.blocked" in actions
            assert "manual_intervention.required" in actions
            assert "auto_remediation.started" not in actions
            manual = db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "manual_intervention.required",
                    AuditLog.resource_id == str(alert.id),
                )
            )
            assert "BLOCKED" in manual.details_json
            assert '"result": "MANUAL_REQUIRED"' in manual.details_json
            assert f'"target": "{host}"' in manual.details_json
            incident = db.session.scalar(select(Incident).where(Incident.alert_id == alert.id))
            assert incident.action_key == _action
            assert incident.blocked is True
            assert incident.manual_required is True
            assert incident.retry_count == 0
            assert incident.verification_failed is False
            assert incident.reason == "management_channel_unavailable"
            blocked = db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "auto_remediation.blocked",
                    AuditLog.resource_id == str(alert.id),
                )
            )
            assert '"playbook_executed": false' in blocked.details_json
            assert "auto_remediation.started" not in actions
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before


def test_high_reboot_opens_an_incident_and_does_not_run(seeded):
    from app.models import utcnow

    _enable(seeded)
    now = utcnow()
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "AZURE01"))
        alert = Alert(
            server_id=server.id,
            fingerprint="fp-reboot-high",
            alert_name="reboot_required",
            severity="critical",
            status="firing",
            summary="reboot_required",
            starts_at=now,
            created_at=now,
        )
        db.session.add(alert)
        db.session.commit()
        assert maybe_remediate(alert) is None
        incident = db.session.scalar(select(Incident).where(Incident.alert_id == alert.id))
        assert incident.action_key == "reboot_server"
        assert incident.status == "open"
        assert (
            db.session.scalar(select(func.count()).select_from(AutomationJob).where(AutomationJob.alert_id == alert.id))
            == 0
        )
        assert db.session.scalar(select(ApprovalRequest).where(ApprovalRequest.alert_id == alert.id)) is None


def test_running_incident_is_not_duplicated_by_another_alert(seeded):
    from app.models import utcnow
    from app.services.incidents import enter_progress

    _enable(seeded)
    now = utcnow()
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "AZURE01"))
        reboot = Incident(
            server_id=server.id,
            action_key="reboot_server",
            status="open",
            remediation_type="manual",
            retry_count=0,
            manual_required=False,
            verification_failed=False,
            blocked=False,
            opened_at=now,
        )
        db.session.add(reboot)
        db.session.commit()
        enter_progress(reboot, "reboot_server started.")
        db.session.commit()
        alert = Alert(
            server_id=server.id,
            fingerprint="fp-nginx-during-reboot",
            alert_name="nginx_down",
            severity="critical",
            status="firing",
            summary="nginx_down",
            starts_at=now,
            created_at=now,
        )
        db.session.add(alert)
        db.session.commit()
        assert maybe_remediate(alert) is None
        active = db.session.scalars(
            select(Incident).where(
                Incident.server_id == server.id,
                Incident.status.in_(("open", "acknowledged", "in_progress")),
            )
        ).all()
        assert [row.action_key for row in active] == ["reboot_server"]
        assert (
            db.session.scalar(
                select(func.count()).select_from(AutomationJob).where(AutomationJob.server_id == server.id)
            )
            == 0
        )


def test_same_action_reuses_one_open_incident(seeded):
    from app.models import utcnow
    from app.services.remediation import _create_incident

    now = utcnow()
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "WEB01"))
        first_alert = Alert(
            server_id=server.id,
            fingerprint="fp-dup-a",
            alert_name="nginx_down",
            severity="critical",
            status="firing",
            summary="nginx_down",
            starts_at=now,
            created_at=now,
        )
        second_alert = Alert(
            server_id=server.id,
            fingerprint="fp-dup-b",
            alert_name="NginxDown",
            severity="critical",
            status="firing",
            summary="NginxDown",
            starts_at=now,
            created_at=now,
        )
        db.session.add_all([first_alert, second_alert])
        db.session.commit()
        first = _create_incident(server, first_alert, "restart_nginx")
        second = _create_incident(server, second_alert, "restart_nginx")
        assert second.id == first.id
        assert (
            db.session.scalar(
                select(func.count()).select_from(Incident).where(
                    Incident.server_id == server.id,
                    Incident.action_key == "restart_nginx",
                    Incident.status == "open",
                )
            )
            == 1
        )


def test_reboot_verification_uses_mon01_when_the_portal_cannot_reach_exporter(seeded, monkeypatch):
    from app.services.checks import _verify_reboot

    seeded.config["AZURE01_IP"] = "203.0.113.10"
    seeded.config["AZURE01_NGINX_URL"] = "http://203.0.113.10/"
    seeded.config["AZURE01_EXPORTER"] = "203.0.113.10:9100"
    seeded.config["REBOOT_VERIFY_ATTEMPTS"] = 1
    seeded.config["REBOOT_VERIFY_PAUSE_SECONDS"] = 0
    monkeypatch.setattr("app.services.checks.tcp_probe", lambda host, port, timeout=3: (True, 10))

    def http_recovery(url, timeout=3):
        if url.endswith(":9100/metrics"):
            return False, "did not respond"
        return True, "HTTP 200 (20 ms)"

    seen = []
    monkeypatch.setattr("app.services.checks.http_recovery", http_recovery)
    monkeypatch.setattr(
        "app.executors.ansible.controller_http_status",
        lambda url, timeout=5: seen.append(url) or 200,
    )
    with seeded.app_context():
        ok, detail = _verify_reboot(server=None)
    assert ok is True
    assert seen == ["http://203.0.113.10:9100/metrics"]
    assert "HTTP 200 from MON01" in detail
    assert "Nginx HTTP 200" in detail


def test_reboot_verification_records_the_exporter_failure(seeded, monkeypatch):
    from app.services.checks import _verify_reboot

    seeded.config["AZURE01_IP"] = "203.0.113.10"
    seeded.config["AZURE01_NGINX_URL"] = "http://203.0.113.10/"
    seeded.config["AZURE01_EXPORTER"] = "203.0.113.10:9100"
    seeded.config["REBOOT_VERIFY_ATTEMPTS"] = 1
    seeded.config["REBOOT_VERIFY_PAUSE_SECONDS"] = 0
    monkeypatch.setattr("app.services.checks.tcp_probe", lambda host, port, timeout=3: (True, 10))
    monkeypatch.setattr(
        "app.services.checks.http_recovery",
        lambda url, timeout=3: (False, "did not respond") if ":9100" in url else (True, "HTTP 200 (20 ms)"),
    )
    monkeypatch.setattr("app.executors.ansible.controller_http_status", lambda url, timeout=5: None)
    monkeypatch.setattr("app.executors.ansible.azure_node_exporter_localhost_status", lambda timeout=20: None)
    with seeded.app_context():
        ok, detail = _verify_reboot(server=None)
    assert ok is False
    assert "Node Exporter" in detail
    assert "MON01 saw no response" in detail
    assert "AZURE01 localhost saw no response" in detail


def test_reboot_verification_accepts_exporter_on_the_server_itself(seeded, monkeypatch):
    from app.services.checks import _verify_reboot

    seeded.config["AZURE01_IP"] = "203.0.113.10"
    seeded.config["AZURE01_NGINX_URL"] = "http://203.0.113.10/"
    seeded.config["AZURE01_EXPORTER"] = "203.0.113.10:9100"
    seeded.config["REBOOT_VERIFY_ATTEMPTS"] = 1
    seeded.config["REBOOT_VERIFY_PAUSE_SECONDS"] = 0
    monkeypatch.setattr("app.services.checks.tcp_probe", lambda host, port, timeout=3: (True, 10))
    monkeypatch.setattr(
        "app.services.checks.http_recovery",
        lambda url, timeout=3: (False, "did not respond") if ":9100" in url else (True, "HTTP 200 (20 ms)"),
    )
    monkeypatch.setattr("app.executors.ansible.controller_http_status", lambda url, timeout=5: 0)
    monkeypatch.setattr("app.executors.ansible.azure_node_exporter_localhost_status", lambda timeout=20: 200)
    with seeded.app_context():
        ok, detail = _verify_reboot(server=None)
    assert ok is True
    assert "HTTP 200 on AZURE01 localhost" in detail
    assert "Nginx HTTP 200" in detail


def test_committed_reboot_incident_keeps_its_action(seeded):
    from app.models import utcnow
    from app.services.remediation import _bind_incident, _open_manual_incident

    now = utcnow()
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "AZURE01"))
        incident = _open_manual_incident(server, "reboot_server", None)
        approval = ApprovalRequest(
            server_id=server.id,
            incident_id=incident.id,
            action_key="reboot_server",
            service="Host",
            risk="HIGH",
            parameters_json="{}",
            mode="MANUAL",
            status="PENDING_APPROVAL",
            requester_name="admin",
            requester_role="admin",
            final_status="PENDING_APPROVAL",
            execution_result="NOT_RUN",
            verification_result="NOT_RUN",
            requested_at=now,
            expires_at=now,
        )
        db.session.add(approval)
        db.session.commit()
        _bind_incident(incident, server, "restart_nginx")
        assert incident.action_key == "reboot_server"


def test_successful_verification_clears_the_earlier_failure(seeded):
    from app.services.remediation import _apply_manual_incident, _open_manual_incident

    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "AZURE01"))
        incident = _open_manual_incident(server, "reboot_server", None)
        incident.verification_failed = True
        incident.manual_required = True
        incident.reason = "verification_failed"
        job = AutomationJob(
            server_id=server.id,
            incident_id=incident.id,
            trigger_source="manual",
            executor="ansible",
            action_key="reboot_server",
            status="succeeded",
            final_status="SUCCESS",
            verification_result="passed",
            exit_code=0,
        )
        db.session.add(job)
        db.session.commit()
        _apply_manual_incident(incident, job)
        assert incident.status == "resolved"
        assert incident.reason == "success"
        assert incident.verification_failed is False
        assert incident.manual_required is False


def test_each_target_verification_failure_does_not_retry(seeded):
    from app.presentation import job_outcome_label

    from app.services.inventory_sync import sync_inventory

    _enable(seeded)
    seeded.config["RECOVERY_CHECK"] = lambda server, action: (False, "post-check did not match the service port")
    with seeded.app_context():
        sync_inventory()
        for name, instance, action, host in _TARGETS:
            sync_alerts(FakePrometheus([_alert(name, f"fp-ver-{host}", instance)]))
            alert = db.session.scalar(select(Alert).where(Alert.fingerprint == f"fp-ver-{host}"))
            jobs = db.session.scalars(
                select(AutomationJob).where(AutomationJob.alert_id == alert.id).order_by(AutomationJob.id)
            ).all()
            assert len(jobs) == 1
            assert jobs[0].action_key == action
            assert jobs[0].exit_code == 0
            assert jobs[0].verification_result == "failed"
            assert jobs[0].attempt == 1
            assert jobs[0].reason == "verification_failed"
            assert job_outcome_label(jobs[0]) == "VERIFICATION_FAILED"
            incident = db.session.get(Incident, jobs[0].incident_id)
            assert incident.verification_failed is True
            assert incident.manual_required is True
            assert incident.retry_count == 0
            assert maybe_remediate(alert) is None
            failed = db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "auto_remediation.verification_failed",
                    AuditLog.resource_id == str(jobs[0].id),
                )
            )
            executed = db.session.scalar(
                select(AuditLog).where(
                    AuditLog.action == "auto_remediation.executed",
                    AuditLog.resource_id == str(jobs[0].id),
                )
            )
            assert failed is not None
            assert executed is not None
            assert '"result": "VERIFICATION_FAILED"' in failed.details_json
            assert "verification failed after remediation" in failed.details_json
            assert "No retry was performed" in failed.details_json
            assert "Auto-remediation failed" not in failed.details_json
            assert f'"target": "{host}"' in failed.details_json
            if host == "WIN01":
                assert "post-check on port 9182 failed" in failed.details_json
            if host == "AZURE01":
                assert "post-check on port 80 failed" in failed.details_json


def test_successful_start_and_failed_wait_does_not_retry(seeded, monkeypatch):
    from app.executors.base import ExecutionResult
    from app.models import utcnow
    from app.presentation import execution_result_label, job_outcome_label

    output = """TASK [Start app01-web container] ***
changed: [APP01]

TASK [Wait for application port 8080] ***
fatal: [APP01]: FAILED! => {"msg": "Timeout when waiting for 192.168.10.12:8080"}
"""

    def fake_run(**kwargs):
        return ExecutionResult(False, 2, output, utcnow(), utcnow())

    monkeypatch.setattr("app.executors.ansible.run_controller_playbook", fake_run)
    _enable(seeded)
    seeded.config["AUTOMATION_EXECUTOR"] = "ansible"
    seeded.config["MANAGEMENT_CHECK"] = lambda server: None
    seeded.config["RECOVERY_CHECK"] = lambda server, action: (False, "App :8080 is down.")
    with seeded.app_context():
        from app.models import User
        from app.services.automation import dispatch

        operator = db.session.scalar(select(User).where(User.username == "operator"))
        server = db.session.scalar(select(Server).where(Server.name == "APP01"))
        before = db.session.scalar(select(func.count()).select_from(AutomationJob))
        job = enqueue_job(
            server_id=server.id,
            action_key="restart_container",
            parameters={"container_name": "app01-web"},
            trigger_source="manual",
            requested_by=operator.id,
        )
        finished = dispatch(job.id, actor=operator)
        assert db.session.scalar(select(func.count()).select_from(AutomationJob)) == before + 1
        assert finished.action_key == "restart_container"
        assert finished.exit_code == 2
        assert finished.verification_result == "failed"
        assert execution_result_label(finished) == "SUCCESS"
        assert job_outcome_label(finished) == "VERIFICATION_FAILED"


def test_a_new_firing_window_records_the_note_again(seeded):
    from datetime import timedelta

    from app.models import utcnow
    from app.services.remediation import _note_once

    message = "Reason: risk. MANUAL_REQUIRED. restart_docker_service is medium risk, so auto-remediation did not run."
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "APP01"))
        started = utcnow()
        alert = Alert(
            server_id=server.id,
            fingerprint="fp-note-window",
            alert_name="container_down",
            source="live",
            severity="critical",
            status="firing",
            summary="APP01 container_down",
            starts_at=started,
            created_at=started,
        )
        db.session.add(alert)
        db.session.commit()
        _note_once("manual_intervention.required", alert, {"message": message, "alert_id": alert.id})
        _note_once("manual_intervention.required", alert, {"message": message, "alert_id": alert.id})
        assert (
            db.session.scalar(
                select(func.count()).select_from(AuditLog).where(
                    AuditLog.action == "manual_intervention.required",
                    AuditLog.resource_id == str(alert.id),
                )
            )
            == 1
        )
        previous = db.session.scalar(
            select(AuditLog).where(
                AuditLog.action == "manual_intervention.required",
                AuditLog.resource_id == str(alert.id),
            )
        )
        previous.created_at = started - timedelta(minutes=10)
        alert.starts_at = started - timedelta(minutes=5)
        db.session.commit()
        _note_once("manual_intervention.required", alert, {"message": message, "alert_id": alert.id})
        _note_once("manual_intervention.required", alert, {"message": message, "alert_id": alert.id})
        assert (
            db.session.scalar(
                select(func.count()).select_from(AuditLog).where(
                    AuditLog.action == "manual_intervention.required",
                    AuditLog.resource_id == str(alert.id),
                )
            )
            == 2
        )


def test_each_probed_outage_uses_its_own_action(seeded):
    from app.services.remediation import consider_live_hosts

    _enable(seeded)
    seeded.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 0
    hosts = [
        {"name": "WEB01", "exporter": "UP", "services": [{"name": "Nginx :80", "status": "UP"}]},
        {
            "name": "APP01",
            "exporter": "UP",
            "services": [
                {"name": "Docker", "status": "UP"},
                {"name": "App :8080", "status": "DOWN"},
            ],
        },
        {"name": "WIN01", "exporter": "DOWN", "services": [{"name": "WinRM :5985", "status": "UP"}]},
    ]
    with seeded.app_context():
        alerts = consider_live_hosts(hosts)
        assert {alert.alert_name for alert in alerts} == {"container_down", "exporter_down"}
        started = {maybe_remediate(alert).action_key for alert in alerts}
        assert started == {"restart_container", "restart_windows_exporter"}
        assert db.session.scalar(
            select(func.count()).select_from(AutomationJob).where(AutomationJob.action_key == "restart_nginx")
        ) == 0
        docker_down = consider_live_hosts(
            [
                {
                    "name": "APP01",
                    "exporter": "UP",
                    "services": [
                        {"name": "Docker", "status": "DOWN"},
                        {"name": "App :8080", "status": "DOWN"},
                    ],
                }
            ]
        )
        assert [alert.alert_name for alert in docker_down] == ["docker_service_down"]
        assert maybe_remediate(docker_down[0]) is None
        approval = db.session.scalar(select(ApprovalRequest).where(ApprovalRequest.alert_id == docker_down[0].id))
        assert approval.action_key == "restart_docker_service"
        assert approval.risk == "MEDIUM"
        assert approval.job_id is None
        assert (
            db.session.scalar(
                select(func.count()).select_from(AutomationJob).where(AutomationJob.action_key == "restart_docker_service")
            )
            == 0
        )


def test_app_down_keeps_the_container_action_when_docker_is_active(seeded):
    from app.services.remediation import consider_live_hosts

    _enable(seeded)
    seeded.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 0
    seeded.config["SERVICE_ACTIVE_CHECK"] = lambda _name, service: service == "docker"
    with seeded.app_context():
        alerts = consider_live_hosts(
            [
                {
                    "name": "APP01",
                    "exporter": "UP",
                    "services": [{"name": "App :8080", "status": "DOWN"}],
                }
            ]
        )
        assert [alert.alert_name for alert in alerts] == ["container_down"]
        job = maybe_remediate(alerts[0])
        assert job.action_key == "restart_container"
        assert (
            db.session.scalar(
                select(func.count()).select_from(AutomationJob).where(AutomationJob.action_key == "restart_docker_service")
            )
            == 0
        )


def test_app_down_selects_docker_only_when_the_service_is_inactive(seeded):
    from app.services.remediation import consider_live_hosts

    _enable(seeded)
    seeded.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 0
    seeded.config["SERVICE_ACTIVE_CHECK"] = lambda _name, _service: False
    with seeded.app_context():
        alerts = consider_live_hosts(
            [
                {
                    "name": "APP01",
                    "exporter": "UP",
                    "services": [{"name": "App :8080", "status": "DOWN"}],
                }
            ]
        )
        assert [alert.alert_name for alert in alerts] == ["docker_service_down"]
        assert maybe_remediate(alerts[0]) is None
        approval = db.session.scalar(select(ApprovalRequest).where(ApprovalRequest.alert_id == alerts[0].id))
        assert approval.action_key == "restart_docker_service"
        assert approval.risk == "MEDIUM"
        assert approval.job_id is None


def test_a_named_docker_probe_outranks_the_lookup(seeded):
    from app.services.remediation import consider_live_hosts

    _enable(seeded)
    seeded.config["SERVICE_ACTIVE_CHECK"] = lambda _name, _service: False
    with seeded.app_context():
        alerts = consider_live_hosts(
            [
                {
                    "name": "APP01",
                    "exporter": "UP",
                    "services": [
                        {"name": "Docker", "status": "UP"},
                        {"name": "App :8080", "status": "DOWN"},
                    ],
                }
            ]
        )
        assert [alert.alert_name for alert in alerts] == ["container_down"]


def test_a_later_outage_opens_a_new_incident_after_retry_limit(seeded):
    from app.models import utcnow

    _enable(seeded)
    seeded.config["AUTO_REMEDIATION_COOLDOWN_SECONDS"] = 0
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "APP01"))
        now = utcnow()
        alert = Alert(
            server_id=server.id,
            fingerprint="fp-later-container",
            alert_name="container_down",
            severity="critical",
            status="firing",
            summary="container_down",
            starts_at=now,
            created_at=now,
        )
        held = Incident(
            server_id=server.id,
            action_key="restart_container",
            status="acknowledged",
            manual_required=True,
            reason="retry_limit",
            opened_at=datetime(2026, 11, 1, tzinfo=timezone.utc),
        )
        db.session.add_all((alert, held))
        db.session.commit()
        held_id = held.id
        job = maybe_remediate(alert)
        assert job is not None
        assert job.action_key == "restart_container"
        assert job.incident_id != held_id
        assert db.session.get(Incident, held_id).status == "acknowledged"
        opened = db.session.get(Incident, job.incident_id)
        assert opened.retry_count == 0
        assert opened.manual_required is False


def test_unit_check_stays_inside_the_dependency_map():
    from app.executors.ansible import _unit_word, controller_unit_active

    assert controller_unit_active("WEB01", "docker") is None
    assert controller_unit_active("APP01", "nginx") is None
    assert controller_unit_active("APP01", "docker;reboot") is None
    assert _unit_word("APP01 | CHANGED | rc=0 | (stdout) active") == "active"
    assert _unit_word("APP01 | FAILED | rc=3 | (stdout) inactive") == "inactive"


def test_host_drawer_does_not_mix_another_servers_retry_limit(seeded, client):
    from app.services.audit import record

    login(client, "viewer")
    with seeded.app_context():
        app01 = db.session.scalar(select(Server).where(Server.name == "APP01"))
        record(
            "manual_intervention.required",
            "alert",
            app01.id,
            {
                "target": "WEB01",
                "action": "restart_nginx",
                "message": (
                    "Reason: retry limit. MANUAL_REQUIRED. "
                    "Auto-remediation reached the retry limit for restart_nginx."
                ),
                "result": "MANUAL_REQUIRED",
            },
            system=True,
        )
    app_text = " ".join(
        f"{item.get('title') or ''} {item.get('message') or ''}"
        for item in client.get("/dashboard/events/APP01").get_json()["events"]
    )
    web_text = " ".join(
        f"{item.get('title') or ''} {item.get('message') or ''}"
        for item in client.get("/dashboard/events/WEB01").get_json()["events"]
    )
    assert "restart_nginx" not in app_text
    assert "restart_nginx" in web_text


def test_azure_nginx_down_runs_when_web01_nginx_is_up(seeded, monkeypatch):
    """The up-check follows the server, so a healthy WEB01 does not hide AZURE01."""
    from app.executors.base import ExecutionResult
    from app.models import utcnow

    _enable(seeded)
    seeded.config["AUTOMATION_EXECUTOR"] = "ansible"
    seeded.config["MANAGEMENT_CHECK"] = lambda server: None
    seeded.config["AZURE01_IP"] = "20.243.24.91"
    seeded.config["AZURE01_NGINX_URL"] = "http://20.243.24.91/"
    seen = {}

    def web_is_up(url, timeout=2):
        if "192.168.10.11" in url:
            return True, "HTTP 200 (4 ms)"
        return False, "did not respond"

    def azure_recovers(url, timeout=3):
        if "20.243.24.91" in url:
            return True, "HTTP 200 (12 ms)"
        return False, "HTTP 404 is not recovery. Expected HTTP 200."

    def fake_run(**kwargs):
        seen.update(kwargs)
        return ExecutionResult(True, 0, "ok", utcnow(), utcnow())

    monkeypatch.setattr("app.services.probes.http_recovery", web_is_up)
    monkeypatch.setattr("app.services.checks.http_recovery", azure_recovers)
    monkeypatch.setattr("app.executors.ansible.run_controller_playbook", fake_run)
    with seeded.app_context():
        server = db.session.scalar(select(Server).where(Server.name == "AZURE01"))
        server.ip_address = "20.243.24.91"
        db.session.commit()
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-azure-not-web", "AZURE01:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-azure-not-web"))
        job = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == alert.id))
        assert alert.server_id == server.id
        assert job.action_key == "restart_nginx"
        assert job.final_status == "SUCCESS"
        assert job.verification_result == "passed"
        assert seen["playbook"] == "~/ansible/playbooks/restart-azure-nginx.yml"


def test_admin_can_switch_auto_remediation_off_without_stopping_the_incident(seeded, client):
    _enable(seeded)
    login(client, "admin")
    page = client.get("/alerts/")
    assert b"Auto-remediation enabled" in page.data
    assert b"Turn off" in page.data
    token = csrf_from(page)
    switched = client.post("/alerts/auto-remediation", data={"csrf_token": token, "enabled": "0"}, follow_redirects=True)
    assert switched.status_code == 200
    assert b"Auto-remediation disabled" in switched.data
    with seeded.app_context():
        sync_alerts(FakePrometheus([_alert("NginxDown", "fp-switch-web", "192.168.10.11:9100")]))
        alert = db.session.scalar(select(Alert).where(Alert.fingerprint == "fp-switch-web"))
        incident = db.session.scalar(select(Incident).where(Incident.alert_id == alert.id))
        job = db.session.scalar(select(AutomationJob).where(AutomationJob.alert_id == alert.id))
        assert incident is not None
        assert incident.action_key == "restart_nginx"
        assert incident.status == "open"
        assert job is None
    restored = client.post(
        "/alerts/auto-remediation",
        data={"csrf_token": csrf_from(client.get("/alerts/")), "enabled": "1"},
        follow_redirects=True,
    )
    assert b"Auto-remediation enabled" in restored.data


def test_operator_cannot_switch_auto_remediation(seeded, client):
    _enable(seeded)
    login(client, "operator")
    page = client.get("/alerts/")
    assert b"Turn off" not in page.data
    token = csrf_from(page)
    response = client.post("/alerts/auto-remediation", data={"csrf_token": token, "enabled": "0"})
    assert response.status_code == 403
