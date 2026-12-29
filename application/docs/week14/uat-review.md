# Rà soát kết quả UAT

Ngày rà soát: 27/12/2026.

Hồ sơ dùng lại: [docs/user-evaluation](../../../docs/user-evaluation/). Không điền thêm người tham gia, thời gian, điểm hay phản hồi.

## Đối chiếu yêu cầu GVHD

| Vai trò | Nội dung cần xác nhận | Dữ liệu đã có | Kết luận |
| --- | --- | --- | --- |
| Viewer | Xem Dashboard, Alert, Incident và trạng thái máy chủ | U01, U02 làm UT-01 đăng nhập và UT-02 Dashboard, chỉ ra máy chủ sự cố. Viewer mở được Dashboard, Alerts, Incidents, Servers. Không có Audit Log và Users. | Đủ cho Dashboard. Tác vụ riêng để Viewer mở Alert, Incident và trạng thái máy chủ chưa được giao trong phiếu. |
| Operator | Xác nhận cảnh báo, xử lý Incident, thực hiện tác vụ được phép | U03, U04, U05 làm UT-03 xem Incident, UT-04 Manual Remediation LOW, UT-05 Request MEDIUM, UT-07 kiểm tra Job và Verification. | Đủ cho Incident, Manual LOW, Request MEDIUM và đọc kết quả. Tác vụ Acknowledge riêng chưa có trên phiếu. |
| Admin | Phê duyệt hoặc từ chối Request, kiểm tra Job và Audit Log | U06, U07, U08 làm UT-06 Approval và UT-07 kiểm tra Job, Verification, phục hồi. | Đủ cho phê duyệt và đọc Job. Tác vụ từ chối Request và mở Audit Log chưa có trên phiếu. |

Ba vai trò đều có người thật. 22 tác vụ đã giao đều Success. Không có Failed.

## Hồ sơ bắt buộc

| Hạng mục | Trạng thái | Nơi lưu |
| --- | --- | --- |
| Danh sách người tham gia ẩn danh | Đủ U01–U08 | [participants.md](../../../docs/user-evaluation/participants.md) |
| Kịch bản và kết quả từng tác vụ | Đủ | [evaluation-plan.md](../../../docs/user-evaluation/evaluation-plan.md), [evaluation-results.md](../../../docs/user-evaluation/evaluation-results.md) |
| Thời gian thực hiện, tỷ lệ hoàn thành | Đủ | Task Success Rate 100% (22/22). Average Completion Time 01:28 |
| Phản hồi người dùng và cải tiến thực tế | Đủ | Phản hồi trong evaluation-results.md. IMP-02 đã làm |
| Hình ảnh hoặc commit của cải tiến | Đủ | [screenshots](../../../docs/user-evaluation/screenshots/), commit `0e06bba` |

Chỉ số giữ nguyên từ phiếu U01–U08:

| Chỉ số | Giá trị |
| --- | --- |
| Số người | 8 |
| Task Success Rate | 100% (22/22) |
| Average Completion Time | 01:28 (88.45 giây) |
| Average Assistance | 0.18 (4/22) |
| Average Satisfaction | 4.58 (183/40) |

U09 và U10 không có phiên. Không điền số cho hai mã này.

## Cải tiến đã làm

U05 yêu cầu nút bật tắt Auto Remediation. Admin dùng Turn off / Turn on trên trang Alerts. Khi tắt, monitoring và Incident vẫn chạy. Ảnh trước và sau nằm trong hồ sơ evaluation. Các góp ý Dashboard, font màu, khác biệt Operator/Admin, nút quay lại và độ trễ trang chưa sửa.

## Đối chiếu với bản PDF luận văn cuối

Bản PDF cuối đã có kết quả UAT ở trang 141, 143 và 165. Các trang đó ghi người tham gia U01–U08, 22/22 Success, thời gian trung bình 01:28 và mức hài lòng 4,58. Bản `KLTN_draft.docx` ngày 23/12 là bản thảo cũ, không dùng để kết luận luận văn chưa có UAT.

Hạn chế dữ liệu gốc vẫn giữ: không có export Google Forms, ngày phiên trên phiếu chưa đối chiếu được bằng timestamp độc lập. Chi tiết ở [uat-timeline.md](uat-timeline.md).
