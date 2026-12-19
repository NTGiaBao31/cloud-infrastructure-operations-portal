# Báo cáo Application — Tuần 11

Nguyễn Thế Gia Bảo – Application / Integration

Trạng thái: Kênh quản trị down tạo job MANAGEMENT_BLOCKED, không trả HTTP 500. HIGH reboot trên AZURE01 có request, job và audit. Job 123 và job 125 fail post-check. Job 127 SUCCESS. Suite 122 test passed. Evidence ở `application/docs/week11/`.

## Công việc được phân công

- Sửa hai test lỗi tại commit `1ee9c98`.
- HIGH risk qua incident trên AZURE01.
- Rà SSO, RBAC, CSRF, secret và approval.
- Không sửa port, firewall, NSG khi chưa đối được file trên MON01.

## Kết quả thực hiện

1. **Regression.** `create_job` bắt `RemediationUnavailable`. Dispatch ghi MANAGEMENT_BLOCKED và không gọi Ansible.
2. **Suite.** 122 passed, 0 failed, 245.49 giây. Hai test tuần 8 nằm trong suite này.
3. **HIGH.** Request 13 job 123 VERIFICATION_FAILED. Request 17 job 127 SUCCESS, Nginx HTTP 200 187 ms, Node Exporter từ MON01.
4. **Request 11.** Vẫn APPROVAL_EXPIRED, job trống.
5. **Còn mở.** INC-105, INC-106, INC-107 OPEN vì kênh quản trị down. Không có ảnh 403, drawer job 71, job 72, hay badge CLOSED.

Báo cáo: [week-11-application.md](week-11-application.md). Bản Word: [week-11-application.docx](week-11-application.docx). Khai báo AI: [ai-usage.md](ai-usage.md).

## Kết quả trên GitHub

| Kết quả | Link | Commit |
| --- | --- | --- |
| Code tuần 11 | [cc4b038](https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1) | cùng link |
| Code tuần 10 | [1ee9c98](https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/1ee9c98d7ea88e154ed62d783e4b11e46d18b33f) | cùng link |
| Báo cáo tuần 10 | [week10](https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/629fb666da27e5fbd75985e989d316be9da4effe/application/docs/week10) | [629fb66](https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/629fb666da27e5fbd75985e989d316be9da4effe) |
| Ảnh và báo cáo tuần 11 | [week11](https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11) | [a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06](https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06) |

## Ảnh

Xem [screenshots/README.md](screenshots/README.md).
