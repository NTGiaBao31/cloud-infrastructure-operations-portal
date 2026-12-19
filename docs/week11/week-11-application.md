# Báo cáo Tuần 11

Nguyễn Thế Gia Bảo – Application / Integration

## Công việc được phân công

- Sửa hai test lỗi tại commit `1ee9c98`: `test_manual_failure_blocked_and_retry_mails` và `test_manual_management_block_does_not_run_the_playbook`. Kênh quản trị down phải thành job Blocked, không trả HTTP 500, và không gọi Ansible.
- Giữ logic phát hiện incident của tuần 10.
- Kiểm thử HIGH risk qua incident trên AZURE01, có approval, job, verification và audit.
- Rà Entra SSO, session, logout, RBAC ở backend, CSRF, SQL injection, XSS, secret, và việc bỏ qua approval.
- Chạy lại toàn bộ test suite sau khi sửa.
- Đối playbook trên GitHub với máy MON01 trước khi đụng port, firewall hoặc NSG. Tuần này không sửa các mục đó.

## Kết quả thực hiện

Giờ dưới đây là giờ portal, đã cộng bảy tiếng. Lab chính chạy tối 04/12 trên `http://localhost:5000`.

### Hai test lỗi tại 1ee9c98

Thầy chạy lại test tại `1ee9c98`: 113 đạt, 2 lỗi, cả hai nằm trong `tests/test_week8.py`. Tại commit tuần 9 `b95ad447` hai test này đạt. Tuần 10 đổi `trigger_manual_remediation`: kênh quản trị down thì ném `RemediationUnavailable` trước khi tạo job. `create_job` không bắt exception đó, nên bấm Trigger remediation thành HTTP 500.

Em bắt `RemediationUnavailable` trong `create_job`. Nếu `management_refusal` có lý do, portal tạo job MANUAL rồi gọi `dispatch`. `dispatch` thấy kênh down thì ghi `MANAGEMENT_BLOCKED`, verification `blocked`, execution `NOT_RUN`, và không gọi executor. Trang job nhận redirect 302, không phải 500. Nguyên nhân không xác định thì chỉ flash cảnh báo và không tạo job. `decide()` cũng bắt exception này sau khi Admin đã approve, để request không vỡ giữa chừng khi playbook không được phép chạy.

Hai test cũ giữ nguyên assertion. Em không sửa test cho đỡ fail. Suite lúc `1ee9c98` là 115 test. Em thêm test cho reboot verification và cho việc không tạo incident trùng, nên suite hiện tại là 122 test. Chạy lại trọn bộ: 122 passed, 0 failed, 245.49 giây.

Bộ ảnh tối 04/12 không có khung manual MANAGEMENT_BLOCKED. Evidence của việc sửa 500 là hai test và suite 122. INC-105, INC-106 và INC-107 mở lúc 22:03 vì `management_channel_unavailable`, vẫn OPEN lúc em đối database. Đó là nhánh auto của tuần 10, không phải nút manual.

### HIGH qua incident trên AZURE01

21:23, Admin `ntgbao@cucbong.id.vn` mở INC-101 từ Manual Remediation, AZURE01, action `reboot_server`, risk HIGH, cause Reboot required. Request 13, MANUAL, expires 21:28. Timeline ghi HIGH approval requested, playbook was not started. Related job trống. Trang incident còn OPEN.

21:25 Admin approve request 13. Audit có `approval.requested` và `approval.approved`. Ảnh chi tiết request 13 lúc đó vẫn để Job trống, execution NOT_RUN, final PENDING_APPROVAL. Hàng chờ cùng phút đã có job 123. Database chốt job 123: MANUAL, admin, exit code 0, execution SUCCESS, verification FAILED, final VERIFICATION_FAILED, chạy 21:25:25 đến 21:26:07, incident 101. Playbook đã chạy. Post-check fail. Dòng lý do trong database là The remediation command completed successfully, but the post-check failed. Em không gọi request 13 là success.

21:35 request 14, cùng action, INC-103. Job 125 cũng exit code 0 và VERIFICATION_FAILED. Không có ảnh riêng của job 125.

21:39 request 15, HIGH, INC-103. Hết hạn 21:44. Decision APPROVAL_EXPIRED lúc 21:49. Job trống. Execution NOT_RUN. Không có ảnh của request 15. Database là căn cứ.

21:50 request 16, approver ghi tên `admin`, job 126 SUCCESS. Verification: AZURE01 is back. SSH :22 is up, Nginx HTTP 200 (204 ms), and Node Exporter HTTP 200 on AZURE01 localhost. INC-103 resolved 21:51. Không có ảnh trang job 126.

22:00 request 17, INC-104, Admin request và approve. Job 127, 22:00:20 đến 22:01:19, exit code 0, execution SUCCESS, verification PASSED. Dòng trên portal: AZURE01 is back. SSH :22 is up, Nginx HTTP 200 (187 ms), and Node Exporter HTTP 200 from MON01. Audit actor `ntgbao@cucbong.id.vn`, role admin, mode MANUAL. Trang INC-104 badge RESOLVED, approval APPROVED, related job 127. Timeline có Detected, Approval Requested, Approval Approved, rồi Remediation Started. Database `closed_at` trùng `resolved_at` lúc 22:01. Ảnh dừng ở badge RESOLVED, không có badge CLOSED. Em không tạo ảnh thay.

Request 11 vẫn APPROVAL_EXPIRED trên hàng chờ tối 04/12, decision 20:25 ngày 20/11, job trống. Một trạng thái, không mở lại.

### LOW vẫn chạy

20:59 job 118, WEB01, `restart_nginx`, AUTO, SYSTEM, risk LOW, approval required No, incident 97, final SUCCESS. Nginx HTTP 200 verified, 297 ms. INC-097 badge RESOLVED, cause Nginx down.

21:02 job 120, WIN01, `restart_windows_exporter`, AUTO, incident 98, final SUCCESS. Metrics HTTP 200 on port 9182, 468 ms. INC-098 badge RESOLVED.

21:12 job 122, WIN01, MANUAL, operator `bui.phuong@cucbong.id.vn`, SUCCESS. Dòng này nằm trên job history, cạnh form HIGH.

### Playbook GitHub và MON01

Em không sửa port, firewall hay NSG. SSH từ máy báo cáo tới `192.168.10.10:22` bị timeout, nên em không đọc file trên MON01 trong lượt này.

Bản trong Git, playbook `reboot-azure01.yml`, có các task: Reboot server, Verify Nginx is active, Verify Node Exporter is active, Verify HTTP port 80, Verify Node Exporter port 9100.

Stdout job 127 trên portal có task tên Wait for node exporter port 9100 và Verify nginx HTTP response. Đó là playbook MON01 đã chạy. Tên task không trùng bản Git. Em để nguyên cả hai bản, không lấy file này đè file kia khi chưa đọc được MON01.

### Rà soát bảo mật

Em đọc code và đối với lab, không có bộ ảnh pentest riêng.

- Entra: đăng nhập bằng authorization code của MSAL. `acquire_token_by_auth_code_flow` trả claims. Role lấy từ claim, không gán trên trang Users. Logout là POST, xóa session và ghi audit `auth.logout`. Cookie session: HttpOnly, SameSite Lax. Secure cookie bật khi `FLASK_ENV=production`. Em không thấy timeout phiên riêng ngoài session Flask.
- RBAC: POST tạo job, retry, approve, acknowledge, close và remediate đều có `roles_required`. Viewer không có nút manual. Test tuần 8 và tuần 9 vẫn cấm viewer và cấm operator request HIGH. Bộ ảnh tuần này không có trang 403.
- CSRF: Flask-WTF bật cho form. Webhook là route `csrf.exempt` duy nhất em thấy. Parameter lạ trên form job bị 400.
- SQL và XSS: truy vấn đi qua SQLAlchemy. Template Jinja escape mặc định. Em không thấy câu SQL ghép chuỗi trong luồng job.
- Secret: `.env` không nằm trong commit. Client secret và private key không có trong 13 file của commit tuần 11. Key SSH tới AZURE01 vẫn để trong inventory trên MON01, portal không gửi key đó.
- Approval: request pending, rejected hoặc expired không có job. Request 15 hết hạn, job trống. Request 13 và 14 chỉ chạy sau khi Admin approve. Operator không approve.

Em không chạy pip-audit hay bandit trong môi trường này, nên không đưa một bảng CVE. Phần em chạy được là suite 122 test.

### Việc còn mở lúc đối database

INC-082 đến INC-085 vẫn OPEN từ 28/11, kênh quản trị down. INC-087 vẫn ACKNOWLEDGED. INC-105 WEB01, INC-106 APP01 và INC-107 WIN01 mở 22:03 ngày 04/12, reason `management_channel_unavailable`, chưa có job success. Drawer job 71, job 72 và trang 403 vẫn không có ảnh. Em không tạo ảnh thay.

## GitHub

| Kết quả | Commit message | Link | Commit |
| --- | --- | --- | --- |
| Code tuần 11 | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/cc4b0386889048629681ac21c94e957ae647c3c1/application | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Bắt kênh quản trị down | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/cc4b0386889048629681ac21c94e957ae647c3c1/application/app/blueprints/automation.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Approval không vỡ khi không chạy được | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/cc4b0386889048629681ac21c94e957ae647c3c1/application/app/services/approval.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Post-check reboot | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/cc4b0386889048629681ac21c94e957ae647c3c1/application/app/services/checks.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| HTTP check từ MON01 | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/cc4b0386889048629681ac21c94e957ae647c3c1/application/app/executors/ansible.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Test tuần 8 | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/cc4b0386889048629681ac21c94e957ae647c3c1/application/tests/test_week8.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Test reboot và incident | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/cc4b0386889048629681ac21c94e957ae647c3c1/application/tests/test_auto_remediation.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Code tuần 10 | Add the incident lifecycle and link each state to its job or approval. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/1ee9c98d7ea88e154ed62d783e4b11e46d18b33f | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/1ee9c98d7ea88e154ed62d783e4b11e46d18b33f |
| Báo cáo tuần 10 | Link the week 10 screenshots and report to their commit. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/629fb666da27e5fbd75985e989d316be9da4effe/application/docs/week10 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/629fb666da27e5fbd75985e989d316be9da4effe |
| Thư mục tuần 11 | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |
| Báo cáo Word tuần 11 | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11/week-11-application.docx | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |
| INC-101 chờ duyệt | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11/screenshots/inc101-open-high.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |
| Request 13 pending | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11/screenshots/approval13-pending.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |
| Job 127 SUCCESS | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11/screenshots/job127-verified.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |
| INC-104 resolved | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11/screenshots/inc104-resolved.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |
| Request 11 vẫn hết hạn | Add the week 11 regression and high-risk reboot report. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06/application/docs/week11/screenshots/approval-queue-history.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/a4f8ff88c3b19de3a4e9d9d910e63bc5820dcf06 |

## Luồng đã kiểm tra

- Hai test tuần 8: management down trả 302, job MANAGEMENT_BLOCKED, executor không được gọi, mail blocked có execution NOT_RUN.
- Suite sau khi sửa: 122 passed, 0 failed, 245.49 giây.
- HIGH pending: INC-101, request 13, 21:23, chưa có job.
- HIGH approved nhưng post-check fail: job 123 và job 125, exit code 0, VERIFICATION_FAILED.
- HIGH expired: request 15, không có job. Không có ảnh.
- HIGH success: job 126 và job 127. Ảnh là job 127, Nginx HTTP 200 187 ms, Node Exporter HTTP 200 từ MON01.
- LOW: job 118 WEB01 297 ms, job 120 WIN01 468 ms.
- Request 11 vẫn APPROVAL_EXPIRED.
- Không có ảnh drawer job 71, job 72, trang 403, badge CLOSED, hay manual MANAGEMENT_BLOCKED.
- INC-105, INC-106, INC-107 còn OPEN vì kênh quản trị down.
- Playbook Git và stdout MON01 khác tên task. Em không sửa port, firewall, NSG.

## Ảnh test case

![04/12 21:24. INC-101 AZURE01, risk HIGH, reboot server, request 13 PENDING_APPROVAL. Playbook chưa chạy.](screenshots/inc101-open-high.jpg)

![04/12 21:25. Hàng chờ. Request 13 HIGH pending, expires 21:28. Request 11 vẫn APPROVAL_EXPIRED từ 20/11.](screenshots/approval13-pending.jpg)

![04/12 21:26. Request 13 đã APPROVED. Ảnh này còn Job trống và execution NOT_RUN. Database sau đó là job 123 VERIFICATION_FAILED.](screenshots/approval13-approved-detail.jpg)

![04/12 21:26. Audit request 13. approval.requested lúc 21:23, approval.approved lúc 21:25. Final trên ảnh vẫn PENDING_APPROVAL.](screenshots/approval13-audit.jpg)

![04/12 21:26. History. Request 13 APPROVED, job 123. Request 11 vẫn APPROVAL_EXPIRED, job trống.](screenshots/approval-queue-history.jpg)

![04/12 21:24. Form manual. AZURE01, Reboot server, risk HIGH, nút Request Approval. Job 122 WIN01 SUCCESS nằm phía dưới.](screenshots/jobs-high-form.jpg)

![04/12 22:02. Job 127. AZURE01 reboot_server, MANUAL, admin, risk HIGH, approval APPROVED, incident 104.](screenshots/job127-header.jpg)

![04/12 22:01. Job 127 verification PASSED. SSH :22, Nginx HTTP 200 187 ms, Node Exporter HTTP 200 từ MON01.](screenshots/job127-verified.jpg)

![04/12 22:02. INC-104 RESOLVED. Request 17 approved, related job 127. Ảnh chưa có badge CLOSED.](screenshots/inc104-resolved.jpg)

![04/12 20:59. Job 118 WEB01 restart_nginx AUTO. Nginx HTTP 200, 297 ms. Incident 97.](screenshots/job118-http200.jpg)

![04/12 21:09. Job 118 header. Risk LOW, approval required No, final SUCCESS, incident 97.](screenshots/job118-header.jpg)

![04/12 21:00. INC-097 RESOLVED. Cause Nginx down, related job 118.](screenshots/inc97-resolved.jpg)

![04/12 21:02. Job 120 WIN01 restart_windows_exporter AUTO. Incident 98, final SUCCESS.](screenshots/job120-header.jpg)

![04/12 21:02. Job 120. Metrics HTTP 200 on port 9182, 468 ms.](screenshots/job120-http200.jpg)

![04/12 21:03. INC-098 RESOLVED. Cause Windows exporter down, related job 120.](screenshots/inc98-resolved.jpg)

## Khai báo sử dụng AI

Công cụ: Cursor (Grok), dùng khi viết code.

Mục đích: Nhờ bắt `RemediationUnavailable` để kênh quản trị down thành job Blocked thay vì HTTP 500, và giữ incident detection của tuần 10. HIGH reboot phải có approval trước khi chạy.

Commit code tuần 11: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1. Commit tuần 10: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/1ee9c98d7ea88e154ed62d783e4b11e46d18b33f.

AI gợi ý tạo job blocked trong `dispatch` thay vì chỉ sửa assertion của hai test.

Phần em tự làm: Em chạy lab tối 04/12, chụp 15 ảnh, đối database, và chạy suite 122 test. Request 13 và request 14 là VERIFICATION_FAILED. Request 17 và job 127 là SUCCESS. Em không SSH được vào MON01 trong lượt viết báo cáo này. Em chịu trách nhiệm về mã nguồn, kết quả test trên lab và nội dung báo cáo này.
