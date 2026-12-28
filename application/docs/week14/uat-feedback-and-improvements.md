# Phản hồi UAT và cải tiến

Số liệu lấy từ phiếu U01–U08. Bản xuất nằm ở [uat-raw-data.csv](uat-raw-data.csv). Timeline nằm ở [uat-timeline.md](uat-timeline.md).

## Ba kịch bản

| Vai trò | Mã | Tác vụ đã giao | Kết quả trên phiếu |
| --- | --- | --- | --- |
| Viewer | U01, U02 | UT-01 đăng nhập, UT-02 chỉ ra máy chủ sự cố trên Dashboard | 4/4 Success |
| Operator | U03, U04, U05 | UT-03 Incident Timeline, UT-04 Manual LOW, UT-05 Request MEDIUM, UT-07 đọc Job và Verification | 12/12 Success |
| Admin | U06, U07, U08 | UT-06 Approval, UT-07 đọc Job và Verification | 6/6 Success |

Tác vụ ngoài vai trò ghi `Không giao` và không vào mẫu số.

Chỗ phiếu chưa giao, đã ghi từ lần rà soát 27/12:

- Viewer chưa có tác vụ riêng để mở Alert, Incident và trạng thái máy chủ.
- Operator chưa có tác vụ Acknowledge riêng.
- Admin chưa có tác vụ từ chối Request và mở Audit Log.

## Thời gian, hoàn thành, hỗ trợ, hài lòng

Tính lại từ 22 tác vụ đã giao. Khớp hồ sơ đã công bố.

| Chỉ số | Giá trị |
| --- | --- |
| Số người | 8 |
| Tác vụ đã giao | 22 |
| Success | 22 |
| Failed | 0 |
| Task Success Rate | 100% (22/22) |
| Tổng thời gian | 1946 giây |
| Average Completion Time | 01:28 (88.45 giây) |
| Average Assistance | 0.18 (4/22) |
| Average Satisfaction | 4.58 (183/40) |

Bốn lần hỗ trợ: U01 UT-02, U02 UT-02, U04 UT-05, U06 UT-07.

Không có tác vụ Failed. Lỗi hoặc khó khăn người dùng ghi lại nằm ở feedback, không làm đổi Result.

| Câu khảo sát | Trung bình |
| --- | --- |
| Giao diện dễ hiểu và dễ sử dụng | 4.25 |
| Dễ xác định máy chủ gặp sự cố | 4.63 |
| Dễ thực hiện quy trình remediation | 4.75 |
| Kết quả xử lý được hiển thị rõ ràng | 4.38 |
| Mức độ hài lòng chung | 4.88 |

U07 không trả lời hai câu mở.

## Phản hồi gắn với cải tiến

| Mã | Phản hồi trên phiếu | Cải tiến | Commit |
| --- | --- | --- | --- |
| U05 | Giao diện nên có nút bật tắt chế độ Auto Remediation | IMP-02. Công tắc Turn off / Turn on trên trang Alerts, chỉ Admin bấm được. Khi tắt, monitoring và Incident vẫn chạy. | `0e06bba` trên nhánh `application`, `9dc9981` trên `main` |
| U01 | Quan sát Dashboard. Dễ nhận biết cho người mới. Màu giao diện hơi khó nhìn. | Không làm. IMP-01 đã bỏ theo yêu cầu sau khi có phiếu. | — |
| U02 | Quan sát tổng thể Dashboard. Cần đơn giản dễ hiểu hơn. | Không làm | — |
| U03 | Font chữ và màu khá khó nhìn 1 chút | Không làm | — |
| U04 | Giao diện Operator và Admin khác nhau nhiều hơn | Không làm | — |
| U06 | Các thao tác muốn quay lại chưa được tối ưu. Các thao tác quay lại chưa trơn tru. | Không làm | — |
| U08 | Hệ thống còn hơi giật lag load chậm 1 chút cảm giác chưa trơn tru | Không làm | — |
| U07 | Không có câu mở | Không có cải tiến từ U07 | — |

Ảnh trước và sau IMP-02: [docs/user-evaluation/screenshots](../../../docs/user-evaluation/screenshots/), commit `a3ac7f5`.

## Đối chiếu với yêu cầu xác thực

Các chỉ số trên tính được từ phiếu đã điền. Chúng chưa được đối chiếu với Google Forms vì không có file Forms. Ngày phiên trên phiếu cũng chưa có nguồn độc lập. Xem [uat-timeline.md](uat-timeline.md).
