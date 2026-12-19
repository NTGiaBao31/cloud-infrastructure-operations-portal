# Cách chạy các kiểm tra tuần 13

Từ thư mục gốc repo, dùng virtualenv sẵn có.

```text
.\.venv\Scripts\pip-audit.exe -r requirements.txt --progress-spinner off
.\.venv\Scripts\bandit.exe -r app -ll
.\.venv\Scripts\python.exe scripts\secret_scan.py
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
.\.venv\Scripts\python.exe application\docs\week13\scripts\export_remediation_metrics.py
```

`pytest-cov` đã được cài trong môi trường để đo độ phủ. Gói này không nằm trong `requirements.txt` của process portal. Workflow cài thêm bandit, pip-audit và pytest-cov trên runner.

Portal lab không cần mở để chạy các lệnh trên. Database đọc bởi script metrics là `instance/portal.db`.
