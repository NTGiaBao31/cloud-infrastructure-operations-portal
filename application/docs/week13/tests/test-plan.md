# Test plan tuần 13

Bộ sẵn có trước ba case của tuần này là 142 test. Không sửa assertion cũ. Ba case mới kiểm tra đúng chỗ còn thiếu:

| ID | Mục tiêu | Kỳ vọng |
| --- | --- | --- |
| APP-TST-01 | Prometheus không trả lời, probe HTTP/TCP của host vẫn thành công | Exporter `UNKNOWN`, host `Healthy`, CPU/memory `N/A`. Backend unavailable là tín hiệu riêng. |
| APP-TST-02 | Prometheus không trả lời và probe trực tiếp thất bại | Exporter vẫn `UNKNOWN`, host `Unreachable` vì máy không trả lời. |
| APP-TST-03 | `AZURE01_IP` là địa chỉ unspecified | `configured` là false, IP lưu thành chuỗi trống, không probe địa chỉ đó. |

Các nhóm đã có, giữ nguyên:

| Nhóm | File | Việc được kiểm |
| --- | --- | --- |
| Đăng nhập và RBAC | `test_auth_rbac.py`, `test_week7.py`, `test_week8.py`, `test_week9.py` | Viewer, Operator, Admin, approval, mail |
| Phân loại và auto remediation | `test_auto_remediation.py`, `test_week10.py`, `test_remediation.py` | Runbook, Docker/container, retry, cooldown, HIGH |
| Thực thi và kênh quản trị | `test_automation.py` | Job, blocked, verification |
| Độ tin cậy | `test_week12.py` | Đồng thời, phụ thuộc, restart, nhất quán |
| Probe và dashboard | `test_prometheus.py`, `test_probes.py`, `test_liveboard.py`, `test_checklog.py` | Số liệu, WinRM qua MON01, backend down |
| Dữ liệu | `test_schema.py`, `test_seed.py`, `test_inventory.py`, `test_alert_sync.py`, `test_alert_webhook.py` | Migration, seed, alert |

Case Docker active nhưng container stop đã có từ 16/12 trong `test_app_down_keeps_the_container_action_when_docker_is_active`. Tuần này không viết lại case đó.
