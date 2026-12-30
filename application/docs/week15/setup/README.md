# Setup tuần 15

Portal Flask chạy local, SQLite `instance/portal.db`. Cách mở khi portal đang tắt:

```text
$env:FLASK_APP = "wsgi"
$env:FLASK_DEBUG = "0"
.\.venv\Scripts\flask.exe run --host 127.0.0.1 --port 5000
```

Mở `http://localhost:5000`. Không ghi mật khẩu vào file này.

Ngày 30/12/2026 lúc 19:51, lab và cổng 5000 DOWN. Cần Infra bật lab trước khi UAT bổ sung hoặc diễn tập demo.
