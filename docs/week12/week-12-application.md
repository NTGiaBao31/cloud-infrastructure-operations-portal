# Báo cáo Tuần 12

Nguyễn Thế Gia Bảo – Application / Integration

## Công việc được phân công

- Kiểm tra thư viện bằng pip-audit, đọc mã bằng Bandit, lập bảng CVE và sửa phần nằm trong phạm vi portal.
- Kiểm tra portal khi chạy liên tục, khi nhiều alert tới cùng lúc, khi Prometheus, Alertmanager, MON01 hoặc mail lỗi, và khi process portal khởi động lại.
- Đối chiếu Alert, Incident, Job, Approval và Audit.
- Đọc playbook trên MON01 và báo SHA-256. Không lấy hash từ ảnh.
- Kiểm tra lại SSH AZURE01 và độ dài file mật khẩu vault. Không in mật khẩu.
- Giữ kết quả tuần 11: job blocked khi kênh quản trị down, và không gọi request 13 là success.

## Kết quả thực hiện

Giờ dưới đây là giờ portal, đã cộng bảy tiếng. Lab chính chạy tối 16/12 trên `http://localhost:5000`. Phần reliability và lần quét CVE đầu tiên làm ngày 09/12.

### Playbook trên MON01

Tối 16/12 em SSH được vào `bong@192.168.10.10` và chạy `sha256sum` trên `/home/bong/ansible/playbooks`. Đây là hash của file trên máy, không phải hash chụp từ ảnh. Zip tối nay không có ảnh SHA-256.

Sáu playbook portal đang gọi:

| File | SHA-256 trên MON01 | So với bản Git trước khi đồng bộ |
| --- | --- | --- |
| `reboot-azure01.yml` | `4af61afea40e18e56bc85e3eac8c9de310c1e98814484d527e084090cf4120b1` | khác |
| `restart-docker-service.yml` | `dd55b9363176b36f5efe1f61335a8b114c73e51f800bc9bd06bd50d135fc4aa7` | khác |
| `restart-azure-nginx.yml` | `fc222c5680dc89a2e8abc31f5d000dcea17e22139f8c6592a587f672b87f3ba8` | khác |
| `restart-nginx.yml` | `b3aed9877ea9f093396bdd763b1c017c08366431fbd158762904f3e7b4ec626f` | khác |
| `restart-app-container.yml` | `a7678fc46e5b28612418a58e42ed093dda0bd3f999e19061b8394a3c71e8bf69` | khác |
| `restart-windows-exporter.yml` | `237a6f357b0f6c01a62051858e4030cefdfa1d0f603e0cd6649342c433e06d2c` | khác |

Em đọc sáu file về máy, không thấy khóa riêng hay dòng password. Năm file trùng từng byte với `sha256sum`. `restart-azure-nginx.yml` trên MON01 dùng CRLF nên hash thô là `fc222c56...`. Sau khi đưa về LF để vào Git, nội dung task giữ nguyên và hash Git là `7b13ff80674296c6db6f53bed37d27a4c4b7bb54f99e4ae79c33f44f82082641`. Em không sửa port, firewall hay NSG. Các file `*-fail-test.yml` và `*-week6.yml` vẫn chỉ nằm trên MON01, không đưa vào playbook production.

Bản reboot trên MON01 có task Wait for node exporter port 9100 và Verify nginx HTTP response. Đó là tên task stdout job 127 tuần 11 đang chỉ. Bản Git cũ không có hai tên đó.

### SSH AZURE01 và vault

Từ MON01, tối 16/12, TCP tới `20.243.24.91:22` trả lời. Kết quả lần này là AZURE_SSH_UP. Ảnh cùng tối không phải một trạng thái suốt buổi. 20:11 và 20:12 drawer ghi AZURE01 SSH :22 is down, playbook was not started. 20:13 ghi SSH :22 is up, Restart Nginx can run. Dashboard 20:16 ghi AZURE01 Healthy, SSH UP. Kênh có lúc down rồi lên lại. Em không gọi là đã hết timeout vĩnh viễn.

File vault Ansible là `/home/bong/.ansible/.vault_pass`, khai trong `/home/bong/.ansible.cfg`. `stat` báo 33 byte. Em không in nội dung và không đổi mật khẩu. 33 byte không còn là mật khẩu vài ký tự. CS-01 về mật khẩu ngắn, với lần đo này, không còn đúng với file đang dùng.

### CVE

09/12, `pip-audit -r requirements.txt` báo pytest 8.4.2, CVE-2025-71176, GHSA-6w46-j5rx-g56g, PYSEC-2026-1845. Advisory nói pytest đến 9.0.2 còn lỗi trên UNIX, thư mục `/tmp/pytest-of-{user}`. Bản đã sửa là 9.0.3. Em đổi ràng buộc thành `pytest>=9.0.3,<10`. Môi trường cài 9.2.0. Lỗ hổng nằm ở công cụ test, không nằm ở process portal.

Các gói portal trong lần quét đó không có CVE: Flask 3.1.3, Flask-SQLAlchemy 3.1.1, Flask-Migrate 4.1.0, Flask-Login 0.6.3, Flask-WTF 1.3.0, WTForms 3.3.2, python-dotenv 1.2.4, requests 2.34.2, msal 1.39.0, cryptography 50.0.2, Jinja2 3.1.6, Werkzeug 3.1.9, urllib3 2.8.0, SQLAlchemy 2.1.10.

Tối 16/12 em chạy lại `pip-audit -r requirements.txt`. Kết quả: No known vulnerabilities found. Lần này môi trường đang cài pytest 9.2.0, msal 1.40.0, cryptography 51.0.1 và urllib3 2.8.1. Mọi gói trong file kết quả đều có danh sách lỗ hổng rỗng.

Bandit ngày 09/12, `bandit -r app -ll`, 7 phát hiện Medium B104, không có High. Cả bảy là chuỗi `0.0.0.0` dùng để từ chối địa chỉ AZURE01 chưa cấu hình, không phải lệnh bind mọi interface. Em không thêm `# nosec`. Tối 16/12 em không chạy lại Bandit. Lần quét CVE của tuần này là pip-audit.

### Reliability

14 test mới nằm trong `tests/test_week12.py`. Chúng không bỏ test cũ.

- APP-REL-01 đến 05: ba alert WEB01, APP01, WIN01 cùng lúc, mỗi target một incident và một job. Job APP01 fail không đổi job WEB01 đang SUCCESS. Alert tới khi job còn running không tạo job thứ hai.
- APP-REL-06 đến 09: Prometheus lỗi thì dashboard không giữ số Healthy cũ. Webhook hỏng trả 400 hoặc 503, alert cũ còn. MON01 down thì job blocked, executor không được gọi. Mail lỗi sau khi job đã commit thì job và incident vẫn còn.
- APP-REL-10 đến 14: sau process mới, server, incident OPEN và approval còn hạn vẫn còn. Approval quá hạn thành APPROVAL_EXPIRED, không có job. Job ansible đang chạy thành INTERRUPTED, không gọi lại playbook, không ghi SUCCESS.

Mẫu portal 09/12 chỉ 35 giây, 30/30 `/healthz` trả 200. Mẫu đó không thay cho cửa sổ 24 giờ cùng Infra. Em không kết luận portal không rò bộ nhớ trong 24 giờ.

### Lab tối 16/12

20:10, job 138, WEB01, `restart_nginx`, AUTO, SYSTEM, incident 113, exit code 0, final SUCCESS. Nginx HTTP 200, 327 ms. INC-113 badge RESOLVED, approval Not required.

20:10, job 139, APP01, `restart_container`, AUTO, incident 114, exit code 0, final SUCCESS. Application HTTP 200 on port 8080, 187 ms. INC-114 badge RESOLVED.

20:08, job 137, APP01, `restart_container`, AUTO, incident 112, SUCCESS. Không có ảnh riêng của job 137.

19:48, job 131, WEB01, AUTO, incident 110, SUCCESS.

19:34, job 128 WIN01 AUTO EXECUTION_FAILED, exit code 4. Job 129 cùng incident 107 SUCCESS. 19:38 job 130, operator `bui.phuong@cucbong.id.vn`, MANUAL, incident 109, SUCCESS.

19:49, INC-111, APP01, `restart_docker_service`, MEDIUM. Drawer ghi Incident 111 opened, Approval requested, playbook was not started, và Manual intervention required vì auto không chạy action MEDIUM. Request 18 đến 22 đều APPROVED, job 132 đến 136, exit code 2, execution SUCCESS, verification FAILED, final VERIFICATION_FAILED. Em không gọi các request này là success. Request 23 hết hạn 20:01, request 24 hết hạn 20:09, cả hai không có job, execution NOT_RUN. Hàng chờ 20:15 hiện 20, 21, 22 APPROVED với job 134, 135, 136, và 23, 24 APPROVAL_EXPIRED. INC-111 đến lúc đối database vẫn OPEN, reason `verification_failed`.

INC-108 mở 09/12 20:53 vì kênh AZURE01 down, không có job. Tối 16/12 đã resolved 19:36, reason service restored. INC-105, INC-106 và INC-107 cũng đã RESOLVED trên danh sách 20:15. Tuần 11 các incident này còn OPEN.

Dashboard 20:16: 5 host Healthy, Prometheus Online, AZURE01 SSH UP. Trang Servers lúc 20:16:08, sớm hơn khoảng 40 giây, vẫn ghi MON01 down. Hai ảnh không cùng một nhịp kiểm tra.

## GitHub

| Kết quả | Commit message | Link | Commit |
| --- | --- | --- | --- |
| Code tuần 12 | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/435678f350e006d2a818a22918d8e66376b18d67/application | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| Đối soát sau restart | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/435678f350e006d2a818a22918d8e66376b18d67/application/app/services/recovery.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| Test reliability | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/435678f350e006d2a818a22918d8e66376b18d67/application/tests/test_week12.py | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| Playbook reboot | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/435678f350e006d2a818a22918d8e66376b18d67/application/automation/ansible/playbooks/reboot-azure01.yml | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| Playbook Docker | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/435678f350e006d2a818a22918d8e66376b18d67/application/automation/ansible/playbooks/restart-docker-service.yml | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| Playbook Nginx AZURE01 | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/435678f350e006d2a818a22918d8e66376b18d67/application/automation/ansible/playbooks/restart-azure-nginx.yml | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| pytest CVE | Match the controller playbooks and keep jobs consistent when the portal restarts. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/435678f350e006d2a818a22918d8e66376b18d67/application/requirements.txt | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67 |
| Code tuần 11 | Record a blocked job when management is down and verify reboot with Node Exporter. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1 |
| Báo cáo tuần 11 | Link the week 11 screenshots and report to their commit. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/71aa7112990c7101aa65fc073f5dd7fda2fddcdc/application/docs/week11 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/71aa7112990c7101aa65fc073f5dd7fda2fddcdc |
| Thư mục tuần 12 | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |
| Báo cáo Word tuần 12 | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12/week-12-application.docx | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |
| Job 138 HTTP 200 | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12/screenshots/job138-http200.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |
| Job 139 HTTP 200 | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12/screenshots/job139-http200.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |
| INC-111 chờ duyệt | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12/screenshots/app01-approval-requested.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |
| Request hết hạn | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12/screenshots/approval-queue.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |
| SSH AZURE01 lên | Add the week 12 reliability report and the MON01 playbook hashes. | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1/application/docs/week12/screenshots/azure01-ssh-up.jpg | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/31c38d23d6ccd3de0efaebdfd9bb67f4f41e72f1 |

## Luồng đã kiểm tra

- Hash sáu playbook đọc bằng `sha256sum` trên MON01 tối 16/12. Không dùng ảnh hash.
- SSH AZURE01 từ MON01 lúc kiểm tra lại: UP. Ảnh 20:11 và 20:12 vẫn là DOWN.
- File vault 33 byte. Không in, không đổi.
- pip-audit 09/12 có CVE pytest. pip-audit tối 16/12: No known vulnerabilities found.
- Bandit 09/12: 7 Medium B104. Tối 16/12 không chạy lại.
- Suite tối 16/12: 142 passed, 0 failed, 302.18 giây. `test_week12.py` có 14 hàm. Tuần 11 tại `cc4b038` là 122 hàm.
- LOW success: job 138, 327 ms, INC-113. Job 139, 187 ms, INC-114.
- MEDIUM: INC-111 còn OPEN. Job 132 đến 136 VERIFICATION_FAILED. Request 23 và 24 hết hạn, không có job.
- INC-108, INC-105, INC-106, INC-107 đã resolved. Tuần 11 chúng còn mở.
- Mẫu 35 giây ngày 09/12 không phải cửa sổ 24 giờ.
- Không có ảnh drawer job 71, job 72, trang 403, hay badge CLOSED.

## Ảnh test case

![16/12 20:16. Dashboard. Năm host Healthy. AZURE01 SSH UP. Prometheus Online. Một alert NginxDown còn critical.](screenshots/dashboard-healthy.jpg)

![16/12 20:13. AZURE01 SSH :22 is up. Restart Nginx can run. Phía trên vẫn còn dòng down lúc 20:12.](screenshots/azure01-ssh-up.jpg)

![16/12 20:12. AZURE01 SSH :22 is down. Playbook was not started. Dòng 20:11 phía dưới là up.](screenshots/azure01-ssh-down.jpg)

![16/12 20:16:08. Trang Servers. MON01 down. WEB01, APP01, AZURE01, WIN01 warning. Ảnh này sớm hơn dashboard Healthy.](screenshots/servers-mon01-down.jpg)

![16/12 20:15. Danh sách incident. INC-114, 113, 112 RESOLVED. INC-111 OPEN. INC-108, 107, 106, 105 đã RESOLVED.](screenshots/incidents-list.jpg)

![16/12 19:49. APP01. Incident 111 opened cho restart_docker_service. Auto không chạy vì MEDIUM.](screenshots/app01-incident-opened.jpg)

![16/12 19:49. Cùng drawer. Approval requested. The playbook was not started.](screenshots/app01-approval-requested.jpg)

![16/12 20:15. Hàng chờ. Request 20, 21, 22 APPROVED, job 134, 135, 136. Request 23 và 24 APPROVAL_EXPIRED, không có job.](screenshots/approval-queue.jpg)

![16/12 20:11. Job 138 WEB01 restart_nginx AUTO, risk LOW, incident 113, reason success.](screenshots/job138-header.jpg)

![16/12 20:10. Job 138 verification PASSED. Nginx HTTP 200, 327 ms.](screenshots/job138-http200.jpg)

![16/12 20:11. INC-113 RESOLVED. Related job 138. Approval Not required.](screenshots/inc113-resolved.jpg)

![16/12 19:49. WEB01 drawer. Service is up nên auto không chạy thêm. Incident resolved success.](screenshots/web01-service-up.jpg)

![16/12 20:11. Job 139 APP01 restart_container AUTO, incident 114.](screenshots/job139-header.jpg)

![16/12 20:10. Job 139. Application HTTP 200 on port 8080, 187 ms.](screenshots/job139-http200.jpg)

![16/12 20:11. INC-114 RESOLVED. Cause Container down. Related job 139.](screenshots/inc114-resolved.jpg)

![16/12 20:16. Alerts. AZURE01 nginx_down resolved. WIN01 exporter_down còn firing nhưng service is up, auto không chạy thêm.](screenshots/alerts-resolved.jpg)

![16/12 20:16. Audit. check.down và check.up lúc 20:14 và 20:16. Có restart_windows_exporter trên WIN01.](screenshots/audit-checks.jpg)

![16/12 20:15. Form manual WEB01, risk LOW, nút Trigger remediation. Job history có restart_container SUCCESS lúc 20:10.](screenshots/jobs-manual-form.jpg)

## Khai báo sử dụng AI

Công cụ: Cursor (Grok), dùng khi viết code.

Mục đích: Nhờ kiểm tra portal khi nhiều alert tới cùng lúc, khi phụ thuộc lỗi, và khi process khởi động lại. Job đang chạy không được ghi SUCCESS sau restart. pip-audit dùng để tìm CVE của thư viện.

Commit code tuần 12: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67. Commit tuần 11: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1.

AI gợi ý nâng pytest lên bản đã sửa CVE-2025-71176 và không ghi SUCCESS cho job ansible bị cắt giữa chừng.

Phần em tự làm: Em SSH vào MON01 tối 16/12, đọc hash playbook, đo file vault 33 byte mà không in mật khẩu, kiểm tra lại SSH AZURE01, chụp 18 ảnh, đối database, và chạy lại pip-audit. INC-111 vẫn OPEN. Em chịu trách nhiệm về mã nguồn, kết quả test trên lab và nội dung báo cáo này.
