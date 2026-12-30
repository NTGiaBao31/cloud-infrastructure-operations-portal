# Kế hoạch UAT bổ sung

Ngày lập: 30/12/2026.

Chỉ chạy khi Infra đã bật lab và có người tham gia thật. Không giả lập người dùng. Không điền sẵn thời gian, kết quả hay phản hồi.

Mã người mới bắt đầu từ U11 nếu có phiên. U09 và U10 vẫn để trống vì không có phiên ngày 21/12.

Phiếu trống: [uat-supplement-sheet.md](uat-supplement-sheet.md).

## Điều kiện trước khi mời người dùng

| Điều kiện | Ngày kiểm tra gần nhất | Hiện trạng 30/12 |
| --- | --- | --- |
| Lab MON01, WEB01, APP01, WIN01 trả lời | 30/12/2026 | Chưa đạt. Ping timeout |
| Prometheus `:9090` mở | 30/12/2026 | DOWN |
| Portal `http://localhost:5000` mở | 30/12/2026 | DOWN |
| Có người tham gia thật | 30/12/2026 | Chưa có danh sách mới |

## Tác vụ bổ sung

| ID | Vai trò | Tác vụ | Kết quả mong đợi |
| --- | --- | --- | --- |
| UT-V1 | Viewer | Mở Servers và đọc trạng thái một máy chủ | Đọc được trạng thái. Không có nút remediation |
| UT-V2 | Viewer | Mở Alerts và chỉ ra một cảnh báo | Đọc được danh sách cảnh báo. Không có nút Acknowledge |
| UT-V3 | Viewer | Mở chi tiết một Incident | Đọc được thông tin và lịch sử. Không có nút xử lý |
| UT-O1 | Operator | Acknowledge một cảnh báo đang firing | Cảnh báo chuyển acknowledged. Có dòng audit |
| UT-O2 | Operator | Mở Incident, Acknowledge nếu đang open, đọc timeline | Incident được xác nhận hoặc đọc được trạng thái hiện tại |
| UT-O3 | Operator | Thực hiện tác vụ trong quyền: Manual LOW hoặc Request MEDIUM | Job LOW chạy, hoặc request MEDIUM PENDING. Operator không tự duyệt |
| UT-A1 | Admin | Phê duyệt một request đang PENDING | Request APPROVED. Job chỉ chạy sau khi duyệt |
| UT-A2 | Admin | Mở Audit Log, tìm login, approval hoặc job | Thấy người thực hiện, thời gian và kết quả |
| UT-A3 | Admin | Turn off rồi Turn on Auto-remediation | Banner đổi. Monitoring và Incident vẫn chạy. Kết thúc phiên để Auto-remediation enabled |

Mỗi người chỉ làm tác vụ đúng vai trò. Tác vụ ngoài vai trò ghi `Không giao`.

## Cách ghi khi có phiên thật

Ghi ngày giờ bắt đầu, ngày giờ kết thúc, thời gian hoàn thành, Result `Success` hoặc `Failed`, số lần hỗ trợ, và phản hồi nguyên văn. Không sửa số U01–U08.

Nếu lab vẫn tắt hoặc không có người tham gia, không mở phiên và không điền số.
