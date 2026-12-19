# Software Test Results

## 1. Infrastructure Test Results

| Hạng mục | Tổng số | Passed | Failed |
|---|---:|---:|---:|
| Production Playbooks | 6 | 6 | 0 |
| Controlled Failure | 6 | 6 | 0 |
| Service Recovery | 4 | 4 | 0 |
| Incident Integration | 8 | 8 | 0 |

## 2. Application Automated Testing

| Phiên bản kiểm thử | Total | Passed | Failed | Duration |
|---|---:|---:|---:|---:|
| 04/12/2026 | 122 | 122 | 0 | 245.49s |
| 16/12/2026 | 142 | 142 | 0 | 302.18s |
| 20/12/2026 | 145 | 145 | 0 | 601.36s |

Công cụ kiểm thử: Pytest và pytest-cov.

Mã nguồn kiểm thử: [application/tests](../../application/tests).

Kết quả lần chạy ngày 20/12/2026 đạt tỷ lệ
test case thành công 100%. Độ phủ câu lệnh của `app` là 79% (3945/5004). Chi tiết ở [coverage-report.md](coverage-report.md).

## 3. Service Recovery Results

| Target | Recovery Time | Result |
|---|---:|---|
| WEB01 | 2.116s | PASS |
| APP01 | 2.570s | PASS |
| WIN01 | 3.612s | PASS |
| AZURE01 | 5.247s | PASS |
| Average | 3.386s | PASS |

## 4. Integration and Reliability

| Hạng mục | Kết quả |
|---|---|
| Multi-target Remediation | PASS after retest |
| Monitoring Dependency Recovery | PASS |
| Alertmanager Automatic Recovery | PASS |
| Application Data Persistence | PASS |
| Approval Workflow | PASS |
| Incident Lifecycle | PASS |

## 5. Azure Connectivity Test

| Service | Passed | Failed | Success Rate |
|---|---:|---:|---:|
| SSH - TCP 22 | 6 | 4 | 60% |
| Nginx - TCP 80 | 10 | 0 | 100% |
| Node Exporter - TCP 9100 | 7 | 3 | 70% |

SSH và Node Exporter trên AZURE01 chưa đạt
độ ổn định mong muốn.

## 6. Monitoring Reliability

| Target | Scrape Success Rate |
|---|---:|
| MON01 | 100% |
| WEB01 | 100% |
| APP01 | 100% |
| WIN01 | 97.42% |
| AZURE01 | 89.91% |
| Prometheus | 100% |

Chưa đủ dữ liệu vận hành liên tục trong
24 giờ để xác nhận yêu cầu M05.

## 7. Tài liệu đối chiếu

- [Infrastructure Test Results](../../infrastructure/docs/week10/testing/infrastructure-test-results.md)
- [Incident Integration Results](../../infrastructure/docs/week10/testing/incident-integration-results.md)
- [Application Regression Testing](../../application/docs/week11/week-11-application.md)
- [Application Automated Testing](../../application/docs/week12/week-12-application.md)
- [Code Coverage](coverage-report.md)
- [Coverage XML](reports/coverage.xml)
- [Pytest terminal](reports/pytest-cov.txt)
- [Integration Stability](../../infrastructure/docs/week12/testing/integration-stability-results.md)
- [Azure Connectivity](../../infrastructure/docs/week12/testing/azure-connectivity.md)
- [Monitoring Reliability](../../infrastructure/docs/week12/testing/monitoring-reliability.md)

## 8. Kết luận

Các chức năng chính đã được kiểm thử trên
môi trường Hybrid Cloud thực tế.

Các vấn đề còn tồn tại được ghi nhận trong
Defect Register để tiếp tục theo dõi.
