import sqlite3

c = sqlite3.connect(r"instance/portal.db")
print("RUNNING_OR_QUEUED")
for row in c.execute(
    "select id, action_key, status, executor, final_status, incident_id from automation_jobs where status in ('running', 'queued') order by id"
):
    print(row)
print("SUCCESS_WITHOUT_PASS")
for row in c.execute(
    "select id, final_status, verification_result, status from automation_jobs where final_status = 'SUCCESS' and ifnull(verification_result, '') != 'passed'"
):
    print(row)
print("RESOLVED_BAD")
for row in c.execute(
    "select id, status, reason, verification_failed from incidents where status = 'resolved' and (ifnull(reason, '') != 'success' or verification_failed = 1)"
):
    print(row)
print("PENDING_WITH_JOB")
for row in c.execute(
    "select id, status, job_id from approval_requests where status = 'PENDING_APPROVAL' and job_id is not null"
):
    print(row)
print("COUNTS")
for table in ("alerts", "incidents", "automation_jobs", "approval_requests", "audit_logs"):
    print(table, c.execute(f"select count(*) from {table}").fetchone()[0])
