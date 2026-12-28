# Cách mở portal khi rà soát tuần 14

Từ `E:\KLTN`:

```text
$env:FLASK_APP = "wsgi"
$env:FLASK_DEBUG = "0"
.\.venv\Scripts\flask.exe run --host 127.0.0.1 --port 5000
```

Mở `http://localhost:5000`. Không ghi mật khẩu vào file này.

Ngày 27/12 lab không trả lời. Cần Infra bật MON01 và các máy lab trước khi demo Monitoring hoặc remediation.
