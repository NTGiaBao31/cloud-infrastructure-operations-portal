# Tuần 12 — Application reliability và security

Nguyễn Thế Gia Bảo – Application

Ngày kiểm tra: 09/12/2026. Portal mẫu chạy tại `http://127.0.0.1:5000`, sau đó đã tắt.

| Deliverable | Nội dung |
| --- | --- |
| [application-security-audit.md](application-security-audit.md) | pip-audit trước và sau, Bandit, bảng CVE |
| [application-stability-results.md](application-stability-results.md) | Mẫu vận hành, healthz, log, CPU/RAM |
| [concurrent-processing-results.md](concurrent-processing-results.md) | APP-REL-01 đến APP-REL-05 |
| [dependency-failure-recovery-results.md](dependency-failure-recovery-results.md) | APP-REL-06 đến APP-REL-09 |
| [application-recovery-results.md](application-recovery-results.md) | APP-REL-10 đến APP-REL-14 |
| [data-consistency-validation.md](data-consistency-validation.md) | Đối chiếu Alert, Incident, Job, Approval, Audit |

Test mới nằm ở `tests/test_week12.py`, 14 case. Suite đầy đủ sau các sửa này: **136 passed, 0 failed, 0 skipped**, 318.40 giây. Suite tuần 11 là 122 test. 14 test mới là các case reliability, không bỏ test cũ.
