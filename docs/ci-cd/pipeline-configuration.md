# Pipeline Configuration

File cấu hình: `.github/workflows/application.yml`.

Pipeline dùng mã nguồn, bộ test, `Dockerfile` và `docker-compose.yml` hiện có. Không đổi playbook hay hạ tầng.

## Khi nào chạy

- `push`
- `pull_request`
- `workflow_dispatch`

## Job bắt buộc: Required checks

Job `gates` cài dependency rồi chạy các bước kiểm tra. Job triển khai chỉ bắt đầu khi job này đạt.

1. Checkout source code.
2. Cài Python 3.11 và `requirements.txt`, sau đó cài thêm `bandit`, `pip-audit` và `pytest-cov`.
3. Static analysis: `bandit -r app -ll`.
4. Dependency security scan: `pip-audit -r requirements.txt`.
5. Secret scan: `python scripts/secret_scan.py`.
6. Automated testing: `pytest --cov=app --cov-report=term-missing --cov-report=xml`.

Nếu một bước bắt buộc thất bại, job `deploy` không chạy.

## Job triển khai

Job `deploy` chỉ chạy khi push vào `main` và `needs: gates`.

1. Ghi file `.env` trên runner bằng giá trị CI, không dùng secret của lab.
2. Build image từ `Dockerfile` hiện có bằng `docker compose build`.
3. Triển khai bằng `docker compose up -d`. Service `portal` mở cổng 5000.
4. Health check `GET http://127.0.0.1:5000/healthz`, tối đa 15 lần. Không nhận HTTP 200 thì in log container và fail job.

Địa chỉ health check là cổng 5000 trên chính runner GitHub Actions. Đó không phải địa chỉ public của portal lab.

## Biến môi trường trên runner

| Biến | Giá trị CI |
| --- | --- |
| `SECRET_KEY` | `ci-not-a-credential` |
| `DEMO_USER_PASSWORD` | `ci-not-a-credential` |
| `AUTOMATION_EXECUTOR` | `mock` |
| `AUTO_REMEDIATION_ENABLED` | `false` |
| `NOTIFY_ENABLED` | `false` |
| `FLASK_DEBUG` | `0` |

Executor mock giữ pipeline không gọi Ansible trên MON01.
