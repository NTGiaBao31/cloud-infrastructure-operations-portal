# Dependency failure and recovery

Nguyễn Thế Gia Bảo – Application. Ngày 09/12/2026.

| Case | Kết quả | Quan sát |
| --- | --- | --- |
| APP-REL-06 Prometheus | Đạt | Refresh ném `connection error` thì cache không còn host Healthy và CPU cũ. Trạng thái backend là unavailable. Dashboard không nhận mẫu cũ như mẫu vừa đo |
| APP-REL-07 Alertmanager | Đạt | Check `Alertmanager :9093` DOWN ghi `alertmanager.unavailable`. Payload hỏng trả 400. Exception lúc ingest trả 503, alert cũ không mất. Khi check UP, audit có `alertmanager.recovered`. Webhook sau đó trả 202 và tạo alert |
| APP-REL-08 MON01 | Đạt | `MANAGEMENT_CHECK` báo SSH tới MON01 thất bại. `dispatch` không gọi executor. Job `failed`, verification `blocked`, final status không phải SUCCESS |
| APP-REL-09 Email | Đạt | Transport ném `smtp down` sau khi job đã commit. Job vẫn SUCCESS, incident vẫn resolved |

Khi Prometheus lỗi, `refresh_once` ghi một snapshot Unknown, metric `N/A`, và `IntegrationStatus(False, ...)`. Lần refresh sau thành công thì `_store` thay snapshot đó. Ứng dụng không crash.

Alertmanager trong portal là webhook vào, cộng thêm probe `/-/healthy` trên MON01. Lỗi kết nối được ghi một lần khi trạng thái đổi. Webhook hợp lệ sau đó vẫn được nhận, không cần khởi động lại process.

Trong mẫu portal thật lúc 20:53, audit `prometheus.unavailable` được ghi một lần. AZURE01 Nginx :80 xuống. Portal mở INC-108, reason `management_channel_unavailable`, không tạo job và không chạy playbook. Đây là nhánh chặn kênh quản trị đã có từ tuần 10, không phải reboot.
