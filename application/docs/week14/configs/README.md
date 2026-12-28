# Cấu hình khi rà soát tuần 14

Không đổi `.env`. Các giá trị cần cho demo:

| Mục | Giá trị cần có |
| --- | --- |
| `AUTOMATION_EXECUTOR` | `ansible` |
| `AUTO_REMEDIATION_ENABLED` | `true` |
| Công tắc portal `auto_remediation_enabled` | `true` |
| `PROMETHEUS_BASE_URL` | `http://192.168.10.10:9090` |
| `ANSIBLE_CONTROLLER_HOST` | `192.168.10.10` |

Không ghi secret, mật khẩu hay client secret.
