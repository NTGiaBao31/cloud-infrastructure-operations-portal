# Setup tuần 15

Portal Flask chạy local, SQLite `instance/portal.db`. Cách mở khi portal đang tắt:

```text
$env:FLASK_APP = "wsgi"
$env:FLASK_DEBUG = "0"
.\.venv\Scripts\flask.exe run --host 127.0.0.1 --port 5000
```

Mở `http://localhost:5000`. Không ghi mật khẩu vào file này.

Ngày 30/12/2026 lúc 19:51 và ngày 31/12/2026 lúc 18:08, lab và cổng 5000 DOWN. Cần Infra bật lab trước khi UAT bổ sung hoặc diễn tập demo.

Sau khi sửa ngày 31/12, seed có thêm tài khoản `admin2` để kiểm thử hai Admin khác nhau. Mật khẩu lấy từ `DEMO_USER_PASSWORD`, không ghi vào file này.

Webhook cần `ALERTMANAGER_WEBHOOK_TOKEN` trên máy Portal. Không ghi token thật vào file này.
