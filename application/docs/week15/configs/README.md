# Config tuần 15

Không commit secret. Token webhook thật không ghi vào GitHub, source hoặc log.

| Mục | Giá trị cần có | Ngày đối chiếu |
| --- | --- | --- |
| `AUTOMATION_EXECUTOR` | `ansible` | 31/12/2026 |
| `AUTO_REMEDIATION_ENABLED` | `true` | 31/12/2026 |
| `PROMETHEUS_BASE_URL` | `http://192.168.10.10:9090` | 31/12/2026 |
| `ANSIBLE_CONTROLLER_HOST` | `192.168.10.10` | 31/12/2026 |
| `ALERTMANAGER_WEBHOOK_TOKEN` | Bắt buộc khi triển khai. `.env.example` dùng `change-me-webhook-token`. Máy Portal ngày 31/12 chưa đặt token | 31/12/2026 |
| `APPROVAL_TIMEOUT_MINUTES` | `5` | 31/12/2026 |

Khi chưa cấu hình token, Portal từ chối webhook. Alertmanager phải gửi `X-Webhook-Token` hoặc `Authorization: Bearer` khớp token trên Portal.
