# Tuần 13 — Chất lượng mã, kiểm thử, pipeline và số liệu

Nguyễn Thế Gia Bảo – Application

Ngày kiểm tra: 17/12/2026. Portal lab không được mở lại trong phiên này.

| Deliverable | Nội dung |
| --- | --- |
| [application-security-audit.md](application-security-audit.md) | pip-audit, Bandit, secret scan, trạng thái xử lý |
| [static-analysis-report.md](static-analysis-report.md) | Báo cáo phân tích tĩnh |
| [coding-convention.md](coding-convention.md) | Quy ước mã của portal |
| [tests/test-plan.md](tests/test-plan.md) | Test plan và các case mới |
| [tests/test-results.md](tests/test-results.md) | Kết quả suite và độ phủ |
| [defect-list.md](defect-list.md) | Defect từ tuần 3 đến tuần 13 |
| [open-defects.md](open-defects.md) | Container/Docker, backend/host, defect tuần 12 |
| [cicd.md](cicd.md) | GitHub Actions |
| [performance-metrics.md](performance-metrics.md) | MTTD, MTTR, tỷ lệ thành công |
| [uat.md](uat.md) | Kịch bản Admin, Operator, Viewer |

Suite sau các sửa của tuần này: **145 passed, 0 failed, 0 skipped**. Độ phủ câu lệnh của `app`: **79%** (3945/5004). Ba test mới nằm ở `tests/test_prometheus.py` và `tests/test_inventory.py`. Test cũ không bị viết lại.
