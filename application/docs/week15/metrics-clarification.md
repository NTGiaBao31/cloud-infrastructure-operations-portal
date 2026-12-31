# Rà soát chỉ số đánh giá

Ngày rà soát: 31/12/2026.

Không tính lại M06. Không bổ sung số liệu khi chưa đủ bằng chứng.

## M02 – Failure Detection Rate

Công thức: số sự cố hệ thống phát hiện / tổng số sự cố được tạo × 100%. Mục tiêu ≥ 95%.

| Hạng mục | Ngày đối chiếu | Giá trị | Ghi chú |
| --- | --- | --- | --- |
| Incident trong CSV tuần 14 | 28/12/2026 | 126 incident | Đây là số incident đã có trong database, không phải số sự cố chủ động tạo trong một buổi đo M02 |
| Số sự cố chủ động tạo để đo M02 | 31/12/2026 | Chưa có buổi đo riêng | Không tự điền tỷ lệ M02 |

Chưa đủ bằng chứng để kết luận M02 ≥ 95%.

## M03 – MTTD

Nguồn: `application/docs/week13/metrics/remediation-summary.csv`, xuất tuần 13.

| Cách tính | Ngày xuất | Giá trị | Cách đọc |
| --- | --- | --- | --- |
| MTTD trung bình 30 mẫu không âm | Tuần 13 | 2.073.885,9 giây | `incident.opened_at` trừ `starts_at` của alert. Nhiều alert giữ `starts_at` cũ từ nhiều ngày trước |
| MTTD trong vòng 1 giờ | Tuần 13 | 5 mẫu, trung bình 2,0 giây | Chỉ các cặp alert và incident mở sát nhau |

Hai số không cùng một tập mẫu. 2,0 giây không thay cho 2.073.886 giây. 2.073.886 giây không phải thời gian phát hiện của một sự cố vừa xảy ra.

Mục tiêu cam kết M03 ≤ 60 giây chỉ đọc được trên nhóm mẫu trong vòng 1 giờ. Chưa có buổi đo mới ngày 31/12.

## M06 – Auto Remediation Success Rate

Giữ phân tích bổ sung ngày 28/12/2026: **36/117 incident = 30,77%**. Chưa đạt 90%. Không tính lại vì không có dữ liệu thực nghiệm mới.

## M07 – MTTR

| Loại thời gian | Ngày đo | Giá trị | Cách đọc |
| --- | --- | --- | --- |
| Verification HTTP sau job WEB01 | 20/12/2026 | 233–311 ms | Thời gian kiểm tra HTTP, không phải MTTR |
| Job chạy | 20/12/2026 | 3–4 giây | Thời gian Ansible/job |
| Incident mở đến resolved, Auto WEB01 | 20/12/2026 | 9–10 giây | INC-119, 120, 121, 124 |
| Incident mở đến resolved, Manual WEB01 | 20/12/2026 | 60–120 giây | INC-122, INC-123. Phần lớn là chờ người bấm |
| MTTR trong vòng 1 giờ theo `starts_at` alert cũ | 20/12/2026 | 0 mẫu | Không dùng `starts_at` cũ làm MTTR buổi đo |

HTTP 200 trong vài trăm mili giây không phải MTTR. MTTR cam kết tính từ lúc xảy ra sự cố đến khi xác nhận phục hồi.

## M08 – Recovery Improvement

Giữ kết quả Infra tuần 13: **83,59%** trong phạm vi thử nghiệm WEB01.

Nguồn: nhật ký AI Infrastructure tuần 13. Auto WEB01 trung bình 16 giây, Manual trung bình 97,5 giây. Mốc kết thúc là lần đầu MON01 nhận HTTP 200. Đây không phải MTTR incident Open đến Resolved của Application.

Application buổi 20/12: Auto 9–10 giây, Manual 60–120 giây theo incident mở đến resolved. Không thay 83,59% bằng số mới.

## M31 – Documentation Completion

Danh sách bàn giao trong `docs/project-management/product-commitment-and-metrics.md`:

| STT | Tài liệu yêu cầu | Ngày đối chiếu | Hiện có |
| --- | --- | --- | --- |
| 1 | Mã nguồn Operations Portal | 31/12/2026 | Có |
| 2 | Cấu hình Infrastructure, Network, Azure | 31/12/2026 | Có trên phần Infra |
| 3 | Cấu hình Prometheus, Grafana, Alertmanager | 31/12/2026 | Có trên phần Infra |
| 4 | Ansible Inventory, Playbook, Remediation Policy | 31/12/2026 | Có trên phần Infra |
| 5 | Cấu hình SSO, RBAC, Notification | 31/12/2026 | Có |
| 6 | System Architecture và Deployment Guide | 31/12/2026 | Có SRS, SDD, DG-01, DG-08 |
| 7 | Runbook và hướng dẫn vận hành | 31/12/2026 | Có một phần. Chưa đối chiếu đủ 5/5 nhóm M30 trong buổi này |
| 8 | Bộ test case và kết quả metric | 31/12/2026 | Có. Một số metric còn Pending: M02, M05 |
| 9 | Báo cáo tổng kết đề tài | 31/12/2026 | Có bản luận văn. PDF cuối chưa mở lại trên máy này |
| 10 | Slide và kịch bản demo | 31/12/2026 | Kịch bản demo có. Slide Application đang làm riêng |

M31 chưa kết luận 100% vì slide Application chưa nộp trong hồ sơ này và M02/M05 chưa đủ số.
