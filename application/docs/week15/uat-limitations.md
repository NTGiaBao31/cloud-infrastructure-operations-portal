# Hạn chế UAT tuần 15

Ngày ghi: 30/12/2026. Cập nhật ngày 31/12/2026.

Thầy yêu cầu: khi Infra bật lab thì tổ chức UAT bổ sung nếu có người tham gia, lưu dữ liệu thực tế. Nếu không tổ chức được thì ghi rõ hạn chế.

## Việc đã làm ngày 30/12

- Rà soát tác vụ còn thiếu của Viewer, Operator, Admin.
- Lập kế hoạch và phiếu UAT bổ sung, để trống.
- Kiểm tra lab và portal lúc 19:51.

## Vì sao chưa tổ chức UAT bổ sung

| Điều kiện | Ngày kiểm tra | Kết quả |
| --- | --- | --- |
| Infra bật lab | 30/12/2026 | Lab chưa lên. MON01, WEB01, APP01, WIN01, AZURE01 ping timeout |
| Portal mở để người dùng thao tác | 30/12/2026 | Cổng 5000 DOWN |
| Có người tham gia thật | 30/12/2026 | Không có danh sách người mới. Không tự tạo mã UAT |

Ba điều kiện đều chưa đủ. Không tổ chức phiên ngày 30/12. Không điền thời gian, kết quả hay phản hồi.

Ngày 29/12 Application cũng không tổ chức được phiên mới vì lab và portal DOWN.

Ngày 31/12/2026 lúc 18:08 lab và portal vẫn DOWN. Vẫn chưa có người tham gia mới. Không tổ chức phiên bổ sung. Chi tiết: [lab-check-2026-12-31.md](lab-check-2026-12-31.md), [uat-follow-up.md](uat-follow-up.md).

## Hạn chế giữ từ hồ sơ U01–U08

1. Không có export Google Forms hay Microsoft Forms.
2. Ngày 18/12, 19/12, 20/12 chỉ nằm trên phiếu, chưa đối chiếu được bằng timestamp độc lập.
3. Phiếu được điền ngày 21/12, sau khi báo cáo tuần 13 đã ghi chưa có người tham gia.
4. Tác vụ tuần 15 yêu cầu chưa có trên phiếu: Viewer xem máy chủ, cảnh báo, chi tiết Incident; Operator Acknowledge; Admin Audit Trail và quản lý Auto-remediation.
5. Lần rà soát RBAC ngày 27/12 xác nhận portal có các chức năng đó. Đó là kiểm tra Application, không phải UAT với người dùng thật.

Không dùng số giả để lấp các hạn chế này. Chỉ số đã công bố vẫn là 8 người, 22/22, 01:28, 0.18, 4.58.
