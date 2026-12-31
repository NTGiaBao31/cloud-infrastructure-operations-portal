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
| Pytest | 31/12/2026 | 147 passed | 159 passed, 0 failed |
| Coverage `app` | 31/12/2026 | 79% | 79% (5101 stmts, 1066 miss) |
| Bandit `-ll` | 31/12/2026 | Không ghi lại trong baseline tuần này | No issues identified. Medium 0, High 0 |
| pip-audit | 31/12/2026 | Không ghi lại trong baseline tuần này | No known vulnerabilities found |
| Secret scan | 31/12/2026 | Không ghi lại trong baseline tuần này | No credential patterns in tracked files |
| GitHub Actions | 31/12/2026 | Điền sau push | Điền sau push |

12 test mới nằm ở `tests/test_week15.py`: Separation of Duties, webhook token, approval timeout, Maintenance Mode.

File thô:

- [reports/pytest-coverage.txt](reports/pytest-coverage.txt)
- [reports/bandit.txt](reports/bandit.txt)
- [reports/pip-audit.txt](reports/pip-audit.txt)
- [reports/secret-scan.txt](reports/secret-scan.txt)
