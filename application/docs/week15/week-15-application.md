# Báo cáo Tuần 15

Nguyễn Thế Gia Bảo – Application / Integration

## Công việc được phân công

- Rà soát các tác vụ UAT còn thiếu của Viewer, Operator và Admin.
- Khi Infra bật lab, tổ chức UAT bổ sung nếu có người tham gia. Lưu dữ liệu thực tế.
- Nếu không tổ chức được thì ghi rõ hạn chế theo yêu cầu của thầy.
- Viết báo cáo tuần 15. Ghi ngày kiểm tra trong từng bảng. Phân biệt kết quả Infra ngày 27/12 và Application ngày 29/12.
- Cập nhật bảng giờ, AI log và GitHub.
- Chuẩn bị demo và giải trình M06, MTTD, MTTR, UAT. Phối hợp diễn tập demo với Infra.

Slide Application đang làm riêng. Không làm lại M06 và các nội dung tuần 14 đã được thầy xác nhận.

## Kết quả thực hiện

Giờ dưới đây là giờ máy, UTC+7. Tuần này không đổi code Application. Không chạy lại suite.

### Ngày kiểm tra

| Hạng mục | Người kiểm tra | Ngày kiểm tra | Kết quả |
| --- | --- | --- | --- |
| Azure VM, NIC, NSG, dịch vụ AZURE01 | Infra | 27/12/2026 | VM Running. NSG cho phép TCP 22 và 9100. Dịch vụ trên VM active. TCP từ MON01 vẫn timeout không liên tục |
| M05 cửa sổ 4 giờ | Infra | 27/12/2026 | 5.760/5.760, 100%. M05 vẫn Pending vì chưa đủ 24 giờ |
| Portal, SSO, RBAC | Application | 27/12/2026 | Portal chạy. RBAC đúng. Lab lúc đó không trả lời từ máy portal |
| Lab, portal, Azure Portal từ máy Application | Application | 29/12/2026 | Lab DOWN. Portal DOWN. Azure Portal dừng ở trang Sign in |
| Lab và portal trước UAT bổ sung | Application | 30/12/2026 | Lab DOWN. Portal DOWN |

Ngày 27/12 Infra kiểm tra khi lab còn chạy. Ngày 29/12 Application kiểm tra khi lab và portal đã tắt. Không trộn hai kết quả. Chi tiết: [check-dates.md](check-dates.md).

Lần kiểm tra 30/12: [lab-check-2026-12-30.md](lab-check-2026-12-30.md).

### UAT

Hồ sơ U01–U08 giữ nguyên.

| Chỉ số | Giá trị | Ngày công bố |
| --- | --- | --- |
| Số người | 8 | 21/12/2026 |
| Task Success Rate | 100% (22/22) | 21/12/2026 |
| Average Completion Time | 01:28 | 21/12/2026 |
| Average Assistance | 0.18 | 21/12/2026 |
| Average Satisfaction | 4.58 | 21/12/2026 |

Tác vụ tuần 15 đối chiếu ngày 30/12:

| Vai trò | Tác vụ yêu cầu | Phiếu U01–U08 | Ngày rà soát | Kết luận |
| --- | --- | --- | --- | --- |
| Viewer | Xem trạng thái máy chủ, cảnh báo, chi tiết Incident | Chỉ UT-01 và UT-02 Dashboard | 30/12/2026 | Còn thiếu trên phiếu |
| Operator | Xác nhận cảnh báo | Chưa giao Acknowledge | 30/12/2026 | Còn thiếu trên phiếu |
| Operator | Xử lý Incident, tác vụ trong quyền | UT-03, UT-04, UT-05, UT-07 | 30/12/2026 | Đã có trên phiếu |
| Admin | Phê duyệt yêu cầu | UT-06 | 30/12/2026 | Đã có trên phiếu |
| Admin | Kiểm tra Audit Trail | Chưa giao | 30/12/2026 | Còn thiếu trên phiếu |
| Admin | Quản lý Auto-remediation | Chưa giao. IMP-02 làm ngày 21/12 | 30/12/2026 | Còn thiếu trên phiếu |

Portal có các chức năng còn thiếu. Lần rà soát RBAC ngày 27/12 và code hiện tại xác nhận Viewer xem được Servers, Alerts, Incidents; Operator Acknowledge được; Admin mở Audit Log, Approve, Turn off Auto-remediation. Đó không phải UAT bổ sung.

Ngày 30/12 lab và portal DOWN. Chưa có người tham gia mới. Không tổ chức UAT bổ sung. Không điền thời gian, kết quả hay phản hồi. Phiếu bổ sung để trống.

Hạn chế: [uat-limitations.md](uat-limitations.md). Rà soát: [uat-gap-review.md](uat-gap-review.md). Kế hoạch: [uat-supplement-plan.md](uat-supplement-plan.md). Phiếu trống: [uat-supplement-sheet.md](uat-supplement-sheet.md).

Hạn chế dữ liệu gốc U01–U08 giữ nguyên: không có Forms, ngày phiên chưa đối chiếu được bằng timestamp độc lập.

### M06, MTTD, MTTR

Không tính lại M06. Giữ phân tích bổ sung ngày 28/12: 36/117 = 30,77%. Chưa đạt 90%. Giữ 54/135 = 40,00% để đối chiếu tỷ lệ job.

MTTD và MTTR giữ số tuần 13, xuất 20/12. MTTD trong vòng 1 giờ: 5 mẫu, trung bình 2,0 giây. MTTR trong vòng 1 giờ theo `starts_at` alert cũ: 0 mẫu. Buổi WEB01: Auto mở đến resolved 9–10 giây; Manual 60–120 giây vì chờ người bấm.

Giải trình: [defense-notes.md](defense-notes.md).

### Demo và diễn tập

Kịch bản 7 phần giữ từ tuần 14. Tuần 15 thêm điều kiện diễn tập với Infra: [demo-rehearsal.md](demo-rehearsal.md).

Ngày 30/12 lab DOWN nên chưa diễn tập chung. Cần Infra bật lab trước.

Slide Application đang làm riêng.

### Bảng giờ

| Ngày | Công việc | Số giờ | Kết quả |
| --- | --- | --- | --- |
| 30/12 | Kiểm tra lab và portal | 0,5 giờ (ước tính) | Lab DOWN. Portal DOWN |
| 30/12 | Rà soát tác vụ UAT còn thiếu | 1,5 giờ (ước tính) | Ghi phần phiếu chưa giao |
| 30/12 | Kế hoạch UAT bổ sung và hạn chế | 1 giờ (ước tính) | Không tổ chức phiên |
| 30/12 | Giải trình M06, MTTD, MTTR, UAT và demo | 2 giờ (ước tính) | Giữ số tuần 13 và 14 |
| 30/12 | Báo cáo tuần 15, AI log | 1,5 giờ (ước tính) | Hồ sơ tuần 15 |
| | **Tổng tuần 15 đến 30/12** | **6,5 giờ (ước tính)** | Chưa gồm slide |

Bảng đầy đủ: [work-hours.md](work-hours.md).

## GitHub

Điền link sau commit.

| Kết quả | Link | Commit |
| --- | --- | --- |
| Hồ sơ tuần 15 trên repo nhóm, nhánh `main` | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/b5b5be4357204d393ac4dd000d3dbbcfd8807246/application/docs/week15 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/b5b5be4357204d393ac4dd000d3dbbcfd8807246 |
| Hồ sơ tuần 15 trên repo nhóm, nhánh `application` | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/ff3d045b5dfe510a5ad5179fb4a556447048c564/application/docs/week15 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/ff3d045b5dfe510a5ad5179fb4a556447048c564 |
| Hồ sơ tuần 15 trên repo cá nhân | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/tree/cff22bc6e7820dc0d4d6a7b6d8c1c223914f0404/application/docs/week15 | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/commit/cff22bc6e7820dc0d4d6a7b6d8c1c223914f0404 |

## Việc còn lại

- Infra bật lab.
- UAT bổ sung nếu có người tham gia thật.
- Diễn tập demo với Infra.
- 7 slide Application, đang làm riêng.
- M05 vẫn chưa đủ 24 giờ, theo kết quả Infra ngày 27/12 và Application ngày 29/12.

## Khai báo sử dụng AI

Công cụ: Cursor (Grok).

Mục đích: rà soát tác vụ UAT còn thiếu, ghi hạn chế khi chưa tổ chức được phiên mới, soạn giải trình bảo vệ, và viết báo cáo tuần 15.

AI gợi ý không điền số UAT giả, không tính lại M06, và không trộn kết quả Infra ngày 27/12 với kết quả Application ngày 29/12.

Phần em tự làm: em đối phiếu U01–U08, kiểm tra lab và portal ngày 30/12, chịu trách nhiệm về số liệu và nội dung báo cáo này.
