# Phối hợp diễn tập demo với Infra

Ngày cập nhật: 31/12/2026.

Kịch bản Application giữ 7 phần tuần 14: [demo-script.md](../week14/demo-script.md).

## Hiện trạng

| Hạng mục | Ngày kiểm tra | Kết quả |
| --- | --- | --- |
| Lab | 31/12/2026 | DOWN |
| Portal | 31/12/2026 | DOWN |
| Diễn tập chung với Infra | 31/12/2026 | Chưa chạy |

## Việc Infra cần làm trước diễn tập

1. Bật MON01, WEB01, APP01, WIN01. Kiểm tra AZURE01 nếu demo máy Azure.
2. Xác nhận Prometheus, Grafana, SSH MON01 mở.
3. Cấu hình Alertmanager gửi webhook kèm token khớp Portal. Endpoint `POST /api/alerts/webhook`. Header `X-Webhook-Token` hoặc `Authorization: Bearer`.
4. Báo Application khi target Prometheus UP.

## Việc Application khi lab đã lên

1. Mở portal. Đặt `ALERTMANAGER_WEBHOOK_TOKEN` trên máy Portal, không ghi token vào GitHub.
2. Dùng hai tài khoản Admin khác nhau khi demo Approval. Người tạo request không tự duyệt.
3. Chạy 7 kịch bản. Không dùng INC-111 làm sự cố thành công.
4. Kết thúc buổi, để Auto-remediation enabled.

Giải trình M06, MTTD, MTTR, UAT: [defense-notes.md](defense-notes.md), [metrics-clarification.md](metrics-clarification.md).

Slide Application đang làm riêng.
