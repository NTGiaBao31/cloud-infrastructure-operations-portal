# CI/CD

File workflow: `.github/workflows/application.yml`.

Hai job:

1. `gates` luôn chạy trên push, pull request và `workflow_dispatch`.
2. `deploy` chỉ chạy khi push vào `main` và `needs: gates`. Job deploy không bắt đầu nếu static analysis, pip-audit, secret scan hoặc pytest thất bại.

Thứ tự trong `gates`:

1. Checkout source code.
2. Cài Python 3.11 và `requirements.txt`, rồi cài bandit, pip-audit, pytest-cov.
3. Static analysis: `bandit -r app -ll`.
4. Dependency scan: `pip-audit -r requirements.txt`.
5. Secret scan: `python scripts/secret_scan.py`.
6. Test và coverage: `pytest --cov=app`.

Thứ tự trong `deploy`:

7. Build image từ `Dockerfile` hiện có, tag `portal:<git sha>`.
8. `docker run` cổng 5000, executor mock, auto remediation tắt, notify tắt. Biến mật khẩu trên runner chỉ là giá trị CI, không phải secret lab.
9. Health check lặp `GET http://127.0.0.1:5000/healthz` tối đa 15 lần. Không nhận HTTP 200 thì in log container và fail job. Địa chỉ ghi vào step summary là `http://127.0.0.1:5000` trên chính runner.

## Lần chạy trên máy này

Ngày 17/12 các bước cổng đã chạy local:

| Bước | Kết quả |
| --- | --- |
| Bandit `-ll` | Đạt, không có Medium hoặc High |
| pip-audit | Đạt, không có CVE |
| Secret scan | Đạt, không có mẫu |
| pytest | 145 passed, 0 failed, 0 skipped |

Máy portal không có lệnh `docker`. Bước build, deploy và health check chưa chạy trên laptop. Workflow cũng chưa có lịch sử trên GitHub vì file chưa được push trong phiên này. Địa chỉ công khai của Application chưa có cho đến khi job `deploy` chạy trên runner.
