# Kết quả kiểm thử lại sau khi sửa code

Ngày chạy: 31/12/2026.

Baseline trước khi chỉnh sửa: 147 passed, coverage 79%. Kết quả mới lưu riêng tại đây và trong [reports/](reports/).

## Lệnh đã chạy

```text
python -m pytest -q --cov=app --cov-report=term-missing --cov-report=xml --cov-report=html
bandit -r app -ll
pip-audit -r requirements.txt
python scripts/secret_scan.py
```

## Kết quả thực tế

| Hạng mục | Ngày kiểm tra | Baseline trước sửa | Kết quả mới |
| --- | --- | --- | --- |
| Pytest lần 1 | 31/12/2026 | 147 passed | 159 passed, 0 failed |
| Pytest lần 2 sau sửa `/healthz` | 31/12/2026 | 147 passed | 160 passed, 0 failed |
| Coverage `app` | 31/12/2026 | 79% | 79% (5106 stmts, 1066 miss ở lần 2) |
| Bandit `-ll` | 31/12/2026 | Không ghi lại trong baseline tuần này | No issues identified. Medium 0, High 0 |
| pip-audit | 31/12/2026 | Không ghi lại trong baseline tuần này | No known vulnerabilities found |
| Secret scan | 31/12/2026 | Không ghi lại trong baseline tuần này | No credential patterns in tracked files |

13 test mới nằm ở `tests/test_week15.py`: Separation of Duties, webhook token, approval timeout, Maintenance Mode, `/healthz`.

## GitHub Actions lần push đầu

| Repo | Commit | Ngày | Kết quả | Link |
| --- | --- | --- | --- | --- |
| Portal `main` | `712b585` | 31/12/2026 | Required checks success. Deploy health check failed vì `/healthz` gọi `expire_pending()` khi CI chưa có bảng approval | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/52957362585 |
| Nhóm `application` | `c826e32` | 31/12/2026 | Success | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/actions/runs/52957320236 |
| Nhóm `main` | `5152b4f` | 31/12/2026 | Success. Lần này `main` mới nhận tài liệu; mã Application trên `main` vẫn là bản trước khi sửa health check | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/actions/runs/52957486318 |

Đã sửa `/healthz`: nếu database trả lời thì vẫn HTTP 200 khi vòng hết hạn chưa chạy được.

## GitHub Actions sau khi sửa `/healthz`

| Repo | Commit | Ngày | Kết quả | Link |
| --- | --- | --- | --- | --- |
| Portal `main` | `af4fc20` | 31/12/2026 | Success. Required checks và deploy health check đều đạt | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/52960176807 |
| Nhóm `application` | `30e0d94` | 31/12/2026 | Success | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/actions/runs/52960144010 |
| Nhóm `main` | `36485e2` | 31/12/2026 | Success | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/actions/runs/52960178329 |

File thô:

- [reports/pytest-coverage.txt](reports/pytest-coverage.txt)
- [reports/bandit.txt](reports/bandit.txt)
- [reports/pip-audit.txt](reports/pip-audit.txt)
- [reports/secret-scan.txt](reports/secret-scan.txt)
