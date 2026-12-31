# Giải trình bảo vệ: M06, MTTD, MTTR, UAT

Ngày soạn: 30/12/2026.

Không tính lại M06. Không đo lại MTTD, MTTR. Không điền số UAT mới.

## M06 – Auto-remediation Success Rate

Công thức cam kết: số sự cố đủ điều kiện auto-remediation được khôi phục và verification thành công / tổng số sự cố đủ điều kiện × 100%. Mục tiêu ≥ 90%. Đơn vị là Incident.

| Cách nói | Số | Ngày chốt | Dùng khi bảo vệ |
| --- | --- | --- | --- |
| Tỷ lệ job lab đã chạy | 54/135 = 40,00% | Tuần 13, xuất lại 20/12 | Chỉ để đối chiếu. Đây không phải M06 |
| M06 theo incident | 36/117 = 30,77% | 28/12/2026, phân tích bổ sung sau luận văn | Số giải trình M06. Chưa đạt 90% |

Mẫu số 117 = 113 incident LOW + 4 incident blocked INC-082 đến INC-085. MEDIUM và HIGH không vào mẫu số vì cần approval.

Không loại incident thất bại, blocked, controlled failure, retry hay OPEN để nâng tỷ lệ.

Nói ngắn: M06 chưa đạt. Nguyên nhân chính là kịch bản lỗi tuần 6, kênh quản trị down, verification failed, một phần LOW chỉ được Manual khôi phục, và incident còn OPEN khi lab mất kết nối.

Chi tiết tuần 14: [m06-remediation-analysis.md](../week14/m06-remediation-analysis.md).

## MTTD – Mean Time to Detect

Cam kết M03: thời gian từ lúc xảy ra sự cố đến khi Portal nhận cảnh báo, mục tiêu ≤ 60 giây.

| Số liệu | Giá trị | Ngày xuất | Cách đọc |
| --- | --- | --- | --- |
| MTTD trong vòng 1 giờ | 5 mẫu, trung bình 2,0 giây | 20/12/2026 | Chỉ gồm alert và incident mở sát nhau |
| MTTD toàn bộ mẫu không âm | Trung bình khoảng 16,7 ngày | 17/12/2026 | Gồm alert giữ `starts_at` cũ. Không dùng làm MTTD của một sự cố vừa xảy ra |
| Buổi đo WEB01 | Không lấy 2,0 giây làm MTTD buổi 20/12 | 20/12/2026 | Alert 8 `NginxDown` vẫn giữ `starts_at` 28/10 |

Nói ngắn: khi alert mới và incident mở sát nhau, MTTD đo được khoảng 2 giây, dưới 60 giây. Không lấy trung bình hàng chục ngày từ `starts_at` cũ.

Nguồn: [week-13-application.md](../week13/week-13-application.md).

## MTTR – Mean Time to Recover

Cam kết M07: thời gian từ lúc xảy ra sự cố đến khi dịch vụ được xác nhận phục hồi, mục tiêu ≤ 180 giây với sự cố LOW tự khôi phục.

| Số liệu | Giá trị | Ngày đo | Cách đọc |
| --- | --- | --- | --- |
| MTTR trong vòng 1 giờ theo `starts_at` alert | 0 mẫu | 20/12/2026 | Incident resolved gắn alert có `starts_at` nhiều ngày trước |
| INC-119, 120, 121, 124 Auto WEB01 | Mở đến resolved 9–10 giây | 20/12/2026 | Job chạy 3–4 giây. Verification Nginx HTTP 200 |
| INC-122 Manual | 120 giây | 20/12/2026 | Phần lớn là chờ Operator bấm Run remediation, 114 giây |
| INC-123 Manual | 60 giây | 20/12/2026 | Chờ bấm 54 giây. Job chạy 4 giây |

Nói ngắn: với sự cố LOW Nginx WEB01 đo tối 20/12, Auto phục hồi trong 9–10 giây, dưới 180 giây. Manual cùng loại mất 60–120 giây vì chờ người bấm. Không lấy MTTR theo `starts_at` alert cũ.

M08 so sánh Manual và Auto dùng cùng buổi đo đó. Job chạy gần bằng nhau. Auto nhanh hơn vì không chờ người bấm.

## UAT

| Chỉ số | Giá trị | Ngày công bố |
| --- | --- | --- |
| Người tham gia | U01–U08, 8 người | 21/12/2026 |
| Task Success Rate | 100% (22/22) | 21/12/2026 |
| Average Completion Time | 01:28 | 21/12/2026 |
| Average Assistance | 0.18 | 21/12/2026 |
| Average Satisfaction | 4.58 | 21/12/2026 |

Bản PDF luận văn cuối được yêu cầu ghi ngày 29/12 là đã có UAT ở trang 141, 143 và 165.

Nói ngắn về hạn chế: không có file Forms gốc; ngày phiên trên phiếu chưa có timestamp độc lập; tuần 15 chưa chạy UAT bổ sung vì lab và portal ngày 30/12 và 31/12 đang tắt, chưa có người tham gia mới.

IMP-02 công tắc Auto-remediation gắn góp ý U05, commit `0e06bba`. Các góp ý giao diện khác chưa sửa.

Chi tiết hạn chế tuần 15: [uat-limitations.md](uat-limitations.md).
