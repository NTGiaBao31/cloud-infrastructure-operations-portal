import sqlite3

c = sqlite3.connect(r"instance/portal.db")
print("INCIDENT 108")
print(c.execute("select id, server_id, action_key, status, reason, alert_id, opened_at from incidents where id >= 107").fetchall())
print("AUDIT")
for row in c.execute(
    "select id, created_at, action, resource_type, resource_id from audit_logs where id > 1894 order by id"
):
    print(row)
print("SERVERS")
print(c.execute("select id, name from servers").fetchall())
