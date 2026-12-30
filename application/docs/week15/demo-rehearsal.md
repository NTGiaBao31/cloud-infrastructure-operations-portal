# Phối hợp diễn tập demo với Infra

Ngày lập: 30/12/2026.

Kịch bản Application giữ 7 phần tuần 14: [demo-script.md](../week14/demo-script.md). Tuần 15 bổ sung điều kiện diễn tập và phần giải trình.

## Hiện trạng trước diễn tập

| Hạng mục | Ngày kiểm tra | Kết quả |
| --- | --- | --- |
| Lab | 30/12/2026 | DOWN |
| Portal | 30/12/2026 | DOWN |
| Diễn tập chung với Infra | 30/12/2026 | Chưa chạy. Lab chưa bật |

## Việc Infra cần làm trước khi diễn tập

1. Bật MON01, WEB01, APP01, WIN01. Kiểm tra AZURE01 nếu demo máy Azure.
2. Xác nhận Prometheus `:9090`, Grafana `:3000`, SSH MON01 mở.
3. Báo Application khi 5 máy và target Prometheus UP.
4. Thống nhất sự cố demo: WEB01 Nginx down cho Auto hoặc Manual; APP01 Docker cho Approval. Không reboot AZURE01 trừ khi hội đồng yêu cầu HIGH.

## Việc Application làm khi lab đã lên

1. Mở portal `http://localhost:5000`.
2. Kiểm tra Dashboard không còn Unreachable hàng loạt.
3. Để Auto-remediation enabled, trừ kịch bản Manual có chủ đích.
4. Chạy 7 kịch bản theo demo-script.
5. Nếu INC-125 hoặc INC-126 còn OPEN khi lab lên, xem incident hiện có trước khi tạo sự cố mới.
6. Không dùng INC-111 làm sự cố demo thành công.
7. Kết thúc buổi, Admin để Auto-remediation enabled.

## Thứ tự diễn tập đề xuất

1. SSO và RBAC.
2. Monitoring: Dashboard, Servers, Alerts.
3. Auto-remediation WEB01.
4. Verification trên Job vừa chạy.
5. Manual Remediation nếu còn thời gian.
6. Approval MEDIUM trên APP01.
7. Audit Trail.
8. Giải trình M06, MTTD, MTTR, UAT theo [defense-notes.md](defense-notes.md).

## Việc chưa làm ngày 30/12

Chưa diễn tập với Infra vì lab DOWN. Chưa chụp ảnh demo mới. 7 slide Application đang làm riêng, không nằm trong hồ sơ này.
