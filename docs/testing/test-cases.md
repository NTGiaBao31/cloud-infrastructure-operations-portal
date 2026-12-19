# Software Test Cases

## 1. Infrastructure Testing

| ID | Nội dung kiểm thử | Kết quả mong đợi | Kết quả |
|---|---|---|---|
| INF-01 | Monitoring Targets | Thu thập metrics từ các target | PASS |
| INF-02 | Ansible Connectivity | Kết nối SSH và WinRM | PASS |
| INF-03 | Production Playbooks | 6 action thực thi thành công | PASS |
| INF-04 | Execution Failure | Ghi nhận lỗi thực thi | PASS |
| INF-05 | Verification Failure | Không xác nhận thành công khi dịch vụ chưa phục hồi | PASS |
| INF-06 | Service Recovery | Khôi phục dịch vụ trên 4 target | PASS |
| INF-07 | Management Blocked | Không thực thi khi mất kênh quản trị | PASS |
| INF-08 | Vault Authentication | Xác thực Ansible Vault thành công | PASS |
| INF-09 | Alertmanager Recovery | Tự động khởi động lại sau sự cố | PASS |
| INF-10 | Azure Connectivity | Kết nối SSH và Node Exporter ổn định | FAIL |
| INF-11 | Monitoring Reliability | Đáp ứng yêu cầu thu thập metrics trong 24 giờ | Chưa đủ dữ liệu |

## 2. Application Testing

| ID | Nội dung kiểm thử | Kết quả mong đợi | Kết quả |
|---|---|---|---|
| APP-01 | SSO Authentication | Đăng nhập thành công | PASS |
| APP-02 | RBAC | Kiểm soát thao tác theo vai trò | PASS |
| APP-03 | Auto-remediation | Tự động xử lý action hợp lệ | PASS |
| APP-04 | Manual Remediation | Thực thi theo quyền người dùng | PASS |
| APP-05 | LOW Risk | Thực thi không cần approval | PASS |
| APP-06 | MEDIUM Risk | Chỉ thực thi sau khi được duyệt | PASS |
| APP-07 | HIGH Risk | Chỉ Admin được yêu cầu và phê duyệt | PASS |
| APP-08 | Rejected Request | Không thực thi playbook | PASS |
| APP-09 | Expired Request | Không tạo execution job | PASS |
| APP-10 | Retry Policy | Retry tối đa một lần theo policy | PASS |
| APP-11 | Cooldown | Ngăn remediation lặp liên tục | PASS |
| APP-12 | Duplicate Prevention | Không tạo job thực thi trùng | PASS |
| APP-13 | Incident Lifecycle | Quản lý năm trạng thái Incident | PASS |
| APP-14 | Recurring Incident | Tạo sự cố mới và giữ lịch sử cũ | PASS |
| APP-15 | Audit Trail | Ghi nhận thao tác và người thực hiện | PASS |
| APP-16 | Notification | Gửi thông báo theo sự kiện | PASS |
| APP-17 | Automated Regression | Không có test thất bại | PASS |

Rà soát Application ngày 20/12/2026: không thêm mã test case. APP-01 đến APP-16 giữ PASS theo minh chứng đã có. APP-01 không đăng nhập Entra lại trong lần này. APP-17 vẫn PASS vì suite hiện tại là 145 passed, 0 failed. Các mục Infrastructure và Integration không được kiểm thử lại.

## 3. Integration Testing

| ID | Nội dung kiểm thử | Kết quả |
|---|---|---|
| INT-01 | Incident Creation | PASS |
| INT-02 | Automatic Remediation | PASS |
| INT-03 | Execution Failed Handling | PASS |
| INT-04 | Verification Failed Handling | PASS |
| INT-05 | Manual Handling and Approval | PASS after retest |
| INT-06 | Recurring Incident | PASS |
| INT-07 | RBAC and Audit Trail | PASS |
| INT-08 | Management Blocked | PASS after retest |
| INT-09 | Multi-target Remediation | PASS after retest |
| INT-10 | Monitoring Dependency Recovery | PASS |
| INT-11 | Application Data Persistence | PASS |

## 4. Tài liệu đối chiếu

- [Application Test Source](../../application/tests)
- [Application Weekly Reports](../../application/docs)
- [Infrastructure Weekly Reports](../../infrastructure/docs)
- [Incident Integration Results](../../infrastructure/docs/week10/testing/incident-integration-results.md)
- [Infrastructure Test Results](../../infrastructure/docs/week10/testing/infrastructure-test-results.md)
- [Integration Stability Results](../../infrastructure/docs/week12/testing/integration-stability-results.md)

Các mã test trên được sử dụng để tổng hợp
những kịch bản đã kiểm thử trong quá trình
phát triển và triển khai hệ thống.
