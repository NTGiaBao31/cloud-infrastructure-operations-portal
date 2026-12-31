# Báo cáo Tuần 15

Nguyễn Thế Gia Bảo – Application / Integration

## Công việc được phân công

Ngày 30/12: rà soát UAT bổ sung, giải trình bảo vệ, chuẩn bị demo.

Ngày 31/12: khắc phục các vấn đề GVPB phát hiện khi đối chiếu mã nguồn ngày 30/12, hoàn thiện tài liệu và chuẩn bị bảo vệ. Không phát triển thêm chức năng ngoài phạm vi đề tài.

1. Tách requester và approver.
2. Bắt buộc xác thực webhook.
3. Kiểm tra Approval Timeout.
4. Đồng bộ SRS, SDD, RTM.
5. Rà soát M02, M03, M06, M07, M08, M31.
6. UAT bổ sung khi lab bật, hoặc ghi hạn chế.
7. Kiểm thử lại sau khi sửa code.
8. Cập nhật GitHub.

Slide Application đang làm riêng. Không tính lại M06.

## Kết quả thực hiện

Giờ dưới đây là giờ máy, UTC+7.

### Ngày 30/12

Lab và portal DOWN. Chưa tổ chức UAT bổ sung. Giữ U01–U08: 8 người, 22/22, 01:28, 0.18, 4.58. Chi tiết hồ sơ ngày 30/12 giữ trong các file UAT và [lab-check-2026-12-30.md](lab-check-2026-12-30.md).

### Ngày 31/12 – sửa theo GVPB

| Hạng mục | Ngày kiểm tra | Kết quả |
| --- | --- | --- |
| Admin tự approve request của mình | 31/12/2026 | Denied. Test `test_admin_cannot_approve_own_request` |
| Admin khác approve | 31/12/2026 | Allowed. Test `test_second_admin_can_approve_another_admins_request` |
| Operator tạo MEDIUM, Admin approve | 31/12/2026 | Allowed |
| Operator tạo HIGH | 31/12/2026 | Denied |
| Viewer approve | 31/12/2026 | Denied |
| Webhook không token, token sai, server chưa cấu hình token | 31/12/2026 | HTTP 401. Không tạo Incident hoặc Job |
| Webhook token hợp lệ | 31/12/2026 | Test tự động HTTP 202. Máy Portal chưa đặt token thật nên chưa nhận webhook live |
| Request hết hạn | 31/12/2026 | Không approve được. Không tạo Job. Trạng thái `APPROVAL_EXPIRED` |
| Lab và portal | 31/12/2026 18:08 | DOWN. Sau đó Application mở portal local để kiểm tra timeout và webhook |
| UAT bổ sung | 31/12/2026 | Chưa tổ chức. Lab DOWN, chưa có người tham gia mới |

Hai tài khoản Admin lab: `admin` và `admin2`. Lịch sử request cũ giữ nguyên: 15 APPROVED, 3 REJECTED, 6 APPROVAL_EXPIRED trước lần kiểm tra timeout.

Chi tiết: [security-fixes.md](security-fixes.md).

### Tài liệu

SRS, SDD, RTM cập nhật ngày 31/12 tại repo nhóm. Đối chiếu: [requirements-alignment.md](requirements-alignment.md).

### Chỉ số

Không tính lại M06. Giữ 36/117 = 30,77%. M08 giữ 83,59% trong phạm vi WEB01. M02 chưa có buổi đo riêng. M03 tách 2,0 giây và 2.073.886 giây. M07 tách HTTP recovery với incident Open đến Resolved. M31 chưa kết luận 100%.

Chi tiết: [metrics-clarification.md](metrics-clarification.md).

### Kiểm thử lại

Ngày 31/12/2026: lần 1 là 159 passed. Sau khi sửa `/healthz` cho CI deploy, lần 2 là 160 passed, 0 failed. Coverage 79%. Bandit `-ll` không có finding Medium/High. pip-audit không có lỗ hổng đã biết. Secret scan sạch.

GitHub Actions lần push đầu: Portal required checks đạt, deploy health check lỗi. Sau khi sửa `/healthz`, Portal, nhóm `application` và nhóm `main` đều đạt. Chi tiết: [regression-test-results.md](regression-test-results.md).

Baseline trước sửa: 147 passed, coverage 79%.

Chi tiết: [regression-test-results.md](regression-test-results.md).

### UAT

Giữ U01–U08. Ngày 31/12 không tổ chức phiên bổ sung. Hạn chế: [uat-follow-up.md](uat-follow-up.md).

### Bảng giờ

| Ngày | Công việc | Số giờ | Kết quả |
| --- | --- | --- | --- |
| 30/12 | UAT, giải trình, báo cáo tuần 15 | 6,5 giờ (ước tính) | Hồ sơ ngày 30/12 |
| 31/12 | Sửa Approval, Webhook, Timeout, test, tài liệu, kiểm thử lại | 8 giờ (ước tính) | 160 passed. Lab DOWN nên chưa UAT bổ sung |
| | **Tổng tuần 15** | **14,5 giờ (ước tính)** | Chưa gồm slide |

Bảng đầy đủ: [work-hours.md](work-hours.md).

## GitHub

| Kết quả | Link | Commit |
| --- | --- | --- |
| Hồ sơ tuần 15 trên repo nhóm, nhánh `main` | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/36485e22c7ec7fb7b33ed49d43524530d8200270/application/docs/week15 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/36485e22c7ec7fb7b33ed49d43524530d8200270 |
| Mã và hồ sơ tuần 15 trên repo nhóm, nhánh `application` | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/30e0d9433784ec4192afc29a323675462b03ffc9/application | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/30e0d9433784ec4192afc29a323675462b03ffc9 |
| Mã và hồ sơ tuần 15 trên repo cá nhân | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/tree/af4fc20a33978d69d37f256972861d519e70ddb0 | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/commit/af4fc20a33978d69d37f256972861d519e70ddb0 |
| Actions Portal sau sửa `/healthz` | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/52960176807 | `af4fc20` |
| Actions nhóm `application` | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/actions/runs/52960144010 | `30e0d94` |
| Actions nhóm `main` | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/actions/runs/52960178329 | `36485e2` |

## Việc còn lại

- Infra bật lab và gắn token Alertmanager khớp Portal.
- Đặt `ALERTMANAGER_WEBHOOK_TOKEN` trên máy Portal, không ghi vào GitHub.
- UAT bổ sung nếu có người tham gia thật.
- Diễn tập demo với Infra.
- 7 slide Application, đang làm riêng.

## Khai báo sử dụng AI

Công cụ: Cursor (Grok).

Mục đích: sửa Separation of Duties, bắt buộc webhook token, kiểm tra timeout, đồng bộ tài liệu, rà soát metric, ghi hạn chế UAT, chạy kiểm thử lại, và viết báo cáo tuần 15.

AI gợi ý không điền số UAT giả, không tính lại M06, không ghi token thật vào GitHub, và giữ lịch sử request cũ.

Phần em tự làm: em đối chiếu code với nhận xét GVPB, kiểm tra lab ngày 31/12, chịu trách nhiệm về số liệu và nội dung báo cáo này.
