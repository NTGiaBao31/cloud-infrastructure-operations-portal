# Cách chạy kiểm tra tuần 12

Từ thư mục gốc repo, dùng virtualenv của portal.

```text
.venv\Scripts\pip-audit.exe -r requirements.txt --format json -o application\docs\week12\scans\pip-audit-after.json --progress-spinner off
.venv\Scripts\bandit.exe -r app -f json -o application\docs\week12\scans\bandit-after.json -ll
.venv\Scripts\python.exe -m pytest tests/test_week12.py -q --tb=short
.venv\Scripts\python.exe -m pytest tests -q --tb=line
```

`pip-audit` cần mạng để hỏi advisory. Bandit chỉ đọc mã trong `app/`. Pytest dùng database tạm, không ghi vào `instance/portal.db`.

Đối database lab, chỉ đọc:

```text
.venv\Scripts\python.exe application\docs\week12\scripts\snapshot_state.py
```
