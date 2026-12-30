# Rà soát tác vụ UAT còn thiếu

Ngày rà soát: 30/12/2026.

Người rà soát: Nguyễn Thế Gia Bảo, Application.

Hồ sơ đã công bố: U01–U08, 22/22 Success. Không điền thêm người, thời gian, điểm hay phản hồi.

Ngày kiểm tra giao diện gần nhất khi portal còn chạy: 27/12/2026, Application. Ngày 29/12 và 30/12 portal cổng 5000 DOWN nên không mở lại giao diện.

## Yêu cầu tuần 15 đối với từng vai trò

| Vai trò | Tác vụ tuần 15 yêu cầu | Phiếu U01–U08 đã giao | Ngày đối chiếu phiếu | Kết luận |
| --- | --- | --- | --- | --- |
| Viewer | Xem trạng thái máy chủ | UT-02 chỉ yêu cầu chỉ ra máy chủ sự cố trên Dashboard. Không có tác vụ riêng mở Servers | 30/12/2026 | Còn thiếu trên phiếu |
| Viewer | Xem cảnh báo | Không giao UT mở Alerts | 30/12/2026 | Còn thiếu trên phiếu |
| Viewer | Xem chi tiết Incident | UT-03 không giao cho Viewer | 30/12/2026 | Còn thiếu trên phiếu |
| Operator | Xác nhận cảnh báo | Không có tác vụ Acknowledge riêng | 30/12/2026 | Còn thiếu trên phiếu |
| Operator | Xử lý Incident | UT-03 xem Incident Timeline, 3/3 Success | 30/12/2026 | Đã có trên phiếu |
| Operator | Thực hiện tác vụ trong phạm vi quyền hạn | UT-04 Manual LOW, UT-05 Request MEDIUM, 6/6 Success | 30/12/2026 | Đã có trên phiếu |
| Admin | Phê duyệt yêu cầu | UT-06 Approval, 3/3 Success | 30/12/2026 | Đã có trên phiếu |
| Admin | Kiểm tra Audit Trail | Không giao mở Audit Log | 30/12/2026 | Còn thiếu trên phiếu |
| Admin | Quản lý Auto-remediation | Không giao bật tắt Auto-remediation. IMP-02 làm sau UAT, ngày 21/12 | 30/12/2026 | Còn thiếu trên phiếu |

Admin từ chối Request cũng chưa có trên phiếu U01–U08. Tuần 15 yêu cầu phê duyệt, Audit Trail và Auto-remediation. Tác vụ từ chối vẫn ghi là chưa giao.

## Portal có hỗ trợ các tác vụ còn thiếu

Đối chiếu code và lần rà soát Application ngày 27/12. Không chạy lại UAT. Không bấm remediation trên lab.

| Tác vụ | Portal hỗ trợ | Quyền | Ngày đối chiếu |
| --- | --- | --- | --- |
| Viewer mở Servers, Alerts, Incident | Có. Viewer xem được Dashboard, Alerts, Incidents, Servers | Viewer | 27/12/2026 |
| Operator Acknowledge alert | Có nút Acknowledge trên Alerts. Route chỉ Operator và Admin | Operator, Admin | Code hiện tại, đối chiếu 30/12/2026 |
| Operator Acknowledge Incident | Có nút Acknowledge trên trang Incident | Operator, Admin | Code hiện tại, đối chiếu 30/12/2026 |
| Admin Approve | Có. UT-06 đã chạy | Admin | Phiếu UAT và 27/12/2026 |
| Admin mở Audit Log | Có. Viewer 403, Operator 200, Admin 200 | Operator, Admin | 27/12/2026 |
| Admin Turn off / Turn on Auto-remediation | Có trên trang Alerts, chỉ Admin | Admin | 27/12/2026, commit `0e06bba` |

Portal có chức năng. Phiếu UAT chưa giao các tác vụ đó cho người tham gia. Không lấy lần rà soát RBAC ngày 27/12 thay cho UAT bổ sung.

## Chỉ số UAT đã công bố, giữ nguyên

| Chỉ số | Giá trị | Ngày công bố |
| --- | --- | --- |
| Số người | 8 | 21/12/2026 |
| Task Success Rate | 100% (22/22) | 21/12/2026 |
| Average Completion Time | 01:28 | 21/12/2026 |
| Average Assistance | 0.18 | 21/12/2026 |
| Average Satisfaction | 4.58 | 21/12/2026 |

U09 và U10 không có phiên. Không điền số cho hai mã này.

Hạn chế dữ liệu gốc giữ nguyên: không có export Google Forms, ngày phiên trên phiếu chưa đối chiếu được bằng timestamp độc lập.
