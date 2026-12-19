"""Export remediation timestamps from portal.db for MTTD, MTTR, and success rate.

The portal UI is unchanged. Run from the repository root:

    .\\.venv\\Scripts\\python.exe application\\docs\\week13\\scripts\\export_remediation_metrics.py
"""
import csv
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_DB = ROOT / "instance" / "portal.db"
OUT_DIR = Path(__file__).resolve().parent.parent / "metrics"
LAB_SERVERS = {"WEB01", "APP01", "WIN01", "AZURE01", "MON01"}


def parse_time(value):
    if not value:
        return None
    text = str(value).strip().replace("Z", "+00:00")
    for candidate in (text, text.split(".")[0]):
        try:
            return datetime.fromisoformat(candidate)
        except ValueError:
            continue
    return None


def _median(values):
    if not values:
        return ""
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return f"{ordered[middle]:.1f}"
    return f"{((ordered[middle - 1] + ordered[middle]) / 2):.1f}"


def _mean(values):
    if not values:
        return ""
    return f"{(sum(values) / len(values)):.1f}"


def seconds_between(start, end):
    left = parse_time(start)
    right = parse_time(end)
    if left is None or right is None:
        return ""
    return f"{(right - left).total_seconds():.1f}"


def notification_results(instance_dir):
    path = instance_dir / "notify.log"
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        result = parts[2] if len(parts) > 2 else ""
        if result not in {"accepted", "failed", "skipped"}:
            result = ""
            for token in parts:
                if token in {"accepted", "failed", "skipped"}:
                    result = token
                    break
        if result:
            rows.append(result)
    return rows


def main():
    database = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DB
    if not database.is_file():
        print(f"Database not found: {database}")
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    jobs = connection.execute(
        """
        select
            j.id as job_id,
            j.incident_id,
            j.alert_id,
            j.action_key,
            j.trigger_source,
            j.status as execution_status,
            j.final_status,
            j.verification_result,
            j.started_at,
            j.finished_at,
            a.starts_at as alert_received_at,
            a.created_at as alert_created_at,
            i.opened_at as incident_opened_at,
            i.resolved_at as incident_resolved_at,
            i.status as incident_status,
            s.name as server_name
        from automation_jobs j
        left join alerts a on a.id = j.alert_id
        left join incidents i on i.id = j.incident_id
        left join servers s on s.id = j.server_id
        order by j.id
        """
    ).fetchall()
    notices = notification_results(database.parent)
    detail_path = OUT_DIR / "remediation-metrics.csv"
    with detail_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "server_name",
                "alert_id",
                "alert_received_at",
                "incident_id",
                "incident_opened_at",
                "incident_resolved_at",
                "incident_status",
                "job_id",
                "action_key",
                "trigger_source",
                "remediation_started_at",
                "remediation_finished_at",
                "execution_result",
                "verification_result",
                "final_status",
                "mttd_seconds",
                "mttr_seconds",
                "remediation_seconds",
            ],
        )
        writer.writeheader()
        executed = 0
        succeeded = 0
        automatic = 0
        lab_jobs = 0
        mttd_values = []
        mttr_values = []
        for row in jobs:
            alert_at = row["alert_received_at"] or row["alert_created_at"]
            mttd = seconds_between(alert_at, row["incident_opened_at"])
            mttr = seconds_between(alert_at, row["incident_resolved_at"])
            duration = seconds_between(row["started_at"], row["finished_at"])
            lab = (row["server_name"] or "") in LAB_SERVERS
            if lab:
                lab_jobs += 1
                if row["started_at"]:
                    executed += 1
                if row["final_status"] == "SUCCESS" and row["verification_result"] == "passed":
                    succeeded += 1
                if row["trigger_source"] == "auto":
                    automatic += 1
            if lab and mttd != "" and float(mttd) >= 0:
                mttd_values.append(float(mttd))
            if lab and mttr != "" and float(mttr) >= 0:
                mttr_values.append(float(mttr))
            writer.writerow(
                {
                    "server_name": row["server_name"] or "",
                    "alert_id": row["alert_id"] or "",
                    "alert_received_at": alert_at or "",
                    "incident_id": row["incident_id"] or "",
                    "incident_opened_at": row["incident_opened_at"] or "",
                    "incident_resolved_at": row["incident_resolved_at"] or "",
                    "incident_status": row["incident_status"] or "",
                    "job_id": row["job_id"],
                    "action_key": row["action_key"],
                    "trigger_source": row["trigger_source"],
                    "remediation_started_at": row["started_at"] or "",
                    "remediation_finished_at": row["finished_at"] or "",
                    "execution_result": row["execution_status"] or "",
                    "verification_result": row["verification_result"] or "",
                    "final_status": row["final_status"] or "",
                    "mttd_seconds": mttd,
                    "mttr_seconds": mttr,
                    "remediation_seconds": duration,
                }
            )
    summary_path = OUT_DIR / "remediation-summary.csv"
    job_count = len(jobs)
    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "value"])
        writer.writerow(["jobs", job_count])
        writer.writerow(["lab_jobs", lab_jobs])
        writer.writerow(["summary_scope", "WEB01 APP01 WIN01 AZURE01 MON01, non-negative durations"])
        writer.writerow(["jobs_with_start_time", executed])
        writer.writerow(["verified_success", succeeded])
        writer.writerow(["auto_jobs", automatic])
        writer.writerow(
            ["success_rate", f"{(succeeded / executed):.4f}" if executed else ""]
        )
        writer.writerow(
            ["automation_rate", f"{(automatic / lab_jobs):.4f}" if lab_jobs else ""]
        )
        recent_mttd = [value for value in mttd_values if value <= 3600]
        recent_mttr = [value for value in mttr_values if value <= 3600]
        writer.writerow(["mttd_samples", len(mttd_values)])
        writer.writerow(["mttd_seconds_median", _median(mttd_values)])
        writer.writerow(["mttd_seconds_mean", _mean(mttd_values)])
        writer.writerow(["mttd_within_1h_samples", len(recent_mttd)])
        writer.writerow(["mttd_within_1h_seconds_mean", _mean(recent_mttd)])
        writer.writerow(["mttr_samples", len(mttr_values)])
        writer.writerow(["mttr_seconds_median", _median(mttr_values)])
        writer.writerow(["mttr_seconds_mean", _mean(mttr_values)])
        writer.writerow(["mttr_within_1h_samples", len(recent_mttr)])
        writer.writerow(["mttr_within_1h_seconds_mean", _mean(recent_mttr)])
        writer.writerow(["notify_log_lines", len(notices)])
        writer.writerow(["notify_accepted", notices.count("accepted")])
        writer.writerow(["notify_failed", notices.count("failed")])
        writer.writerow(["notify_skipped", notices.count("skipped")])
    print(detail_path)
    print(summary_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
