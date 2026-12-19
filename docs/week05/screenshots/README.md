# Week 5 screenshots

Lỗi giữ lại cho báo cáo, không xóa job cũ: ngày 2026-10-23 21:20 UTC+7, APP01 vẫn Healthy, Node Exporter :9100 và App :8080 vẫn UP, nhưng portal vẫn chạy `restart_container`. Ansible trên MON01 SSH tới `192.168.10.12:22` rồi fail `No route to host`, recap `unreachable=1`, `failed=0`. Đó là job vô ích vì không có pre-check. Job này vẫn nằm trong lịch sử.

Sau khi sửa, SSH :22 DOWN thì không gọi playbook, không tạo job mới, hiện `Remediation unavailable` và audit `remediation.blocked` với reason `APP01 management channel SSH :22 is down`. Host vẫn Healthy nếu exporter và App còn UP. SSH UP thì `restart_container` chạy bình thường.

Taken 2026-10-28 while WEB01, APP01, WIN01, and MON01 were unreachable from this machine. SSH :22 and WinRM :5985 did not answer, so the portal blocked the playbook and did not record a verification success.

- `01-management-blocked.png` — pre-check reasons for APP01, WEB01, and WIN01. The playbook was not started.
- `02-blocked-job-detail.png` — job 18, trigger remediation from alert NginxDown #8, result Blocked, exit code empty.
- `03-audit-blocked.png` — `remediation.blocked` and `job.result` on that job.
- `04-retry-new-job.png` — job 19 is a new job, retry of job 18. Job 18 was not rewritten.
- `05-alert-job-link.png` — NginxDown suggests Restart Nginx and links job 18 and job 19.
- `06-execute-disabled.png` — Jobs history rows link `restart_nginx` to alert #8. The Execute button in this crop still looks blue. The block text is in `01-management-blocked.png`.
- `07-app01-healthy-ssh-down.png` — APP01 Healthy, exporter and App UP, SSH down at 20:54 after SSH up at 20:53.
- `08-app01-bug-no-precheck.png` — 2026-10-23 21:20 job that ran `restart_container` and got `No route to host`. Kept for the report.
