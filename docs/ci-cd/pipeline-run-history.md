# Pipeline Run History

## Run 1

| Mục | Giá trị |
| --- | --- |
| Workflow | application |
| Link | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50525214893 |
| Sự kiện | push lên `main` |
| Commit | `c7a13d9` |
| Bắt đầu | 20/12/2026 01:42:59 giờ Việt Nam |
| Kết thúc | 20/12/2026 01:46:25 giờ Việt Nam |
| Kết quả | Success |
| Thời gian | 3 phút 26 giây |

### Required checks

Job: https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50525214893/job/155899218627

| Bước | Kết quả |
| --- | --- |
| Checkout source code | Success |
| Install dependencies | Success |
| Static analysis | Success |
| Dependency security scan | Success |
| Secret scan | Success |
| Automated testing and coverage | Success |

Job này mất 2 phút 31 giây. Bước pytest trên runner kết thúc với conclusion Success. Log chi tiết của runner yêu cầu đăng nhập GitHub nên không chép lại số dòng ở đây. Lần chạy local cùng ngày là 145 passed, 0 failed, độ phủ 79%.

### Triển khai và Health Check

Job: https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50525214893/job/155900081403

| Bước | Kết quả |
| --- | --- |
| Build Docker image | Success |
| Deployment | Success |
| Health check | Success |

`docker compose build` và `docker compose up -d` đều Success. Health check gọi `GET http://127.0.0.1:5000/healthz` trên runner. Workflow chỉ ghi Success khi curl nhận được phản hồi thành công. Bước này chạy từ 01:46:20 đến 01:46:22 giờ Việt Nam.

Địa chỉ kiểm tra là `http://127.0.0.1:5000` trên runner GitHub Actions. Portal lab trên laptop không được mở trong lần chạy này, và runner không công bố địa chỉ public.

## Run 2

| Mục | Giá trị |
| --- | --- |
| Link | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50526269110 |
| Sự kiện | push lên `main` |
| Commit | `60a21e9` |
| Bắt đầu | 20/12/2026 01:53:15 giờ Việt Nam |
| Kết thúc | 20/12/2026 01:56:36 giờ Việt Nam |
| Kết quả | Success |

| Bước | Kết quả |
| --- | --- |
| Required checks | Success |
| Automated testing and coverage | Success |
| Build Docker image | Success |
| Deployment | Success |
| Health check | Success |

Job kiểm tra: https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50526269110/job/155902501187

Job triển khai: https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50526269110/job/155903286194

## Run 3

| Mục | Giá trị |
| --- | --- |
| Link | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/actions/runs/50526719950 |
| Commit | `5a4dc18` |
| Kết quả | Success |
| Required checks | Success |
| Build Docker image | Success |
| Deployment | Success |
| Health check | Success |

## Ghi chú

Job triển khai chỉ chạy sau khi Required checks đạt. Các lần chạy đã ghi đều đi hết build, deploy và health check.
