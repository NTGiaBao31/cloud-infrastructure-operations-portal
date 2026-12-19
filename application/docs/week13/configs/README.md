# Cấu hình pipeline

Workflow: `.github/workflows/application.yml`.

Job deploy đặt các biến sau trên container, không đọc `.env` lab:

| Biến | Giá trị trên runner | Mục đích |
| --- | --- | --- |
| `SECRET_KEY` | chuỗi CI, không phải secret lab | Flask khởi động được |
| `DEMO_USER_PASSWORD` | chuỗi CI | Seed không lấy mật khẩu lab |
| `AUTOMATION_EXECUTOR` | `mock` | Container CI không SSH vào MON01 |
| `AUTO_REMEDIATION_ENABLED` | `false` | Health check không tự chạy playbook |
| `NOTIFY_ENABLED` | `false` | Không gửi mail từ runner |

Image dùng `Dockerfile` ở gốc repo: Python 3.11, cổng 5000, `flask run`. Health check gọi `/healthz`.
