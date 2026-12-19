# Software Test Plan

## 1. Mục tiêu kiểm thử

Đánh giá tính chính xác, độ ổn định, bảo mật
và khả năng phục hồi của hệ thống giám sát
và tự động hóa hạ tầng Cloud.

## 2. Phạm vi kiểm thử

- Infrastructure và Monitoring.
- Application và Operations Portal.
- Authentication, SSO và RBAC.
- Auto-remediation và Manual Remediation.
- Approval Workflow.
- Incident Management.
- Audit Trail và Notification.
- Khả năng phục hồi và duy trì dữ liệu.

## 3. Phương pháp kiểm thử

| Phương pháp | Phạm vi |
|---|---|
| Unit Testing | Kiểm thử các thành phần Application. |
| Integration Testing | Tích hợp Application, Monitoring và Ansible. |
| System Testing | Kiểm thử trên các máy chủ thực tế. |
| Regression Testing | Kiểm tra chức năng sau khi sửa lỗi. |
| Security Testing | Kiểm tra phân quyền và kiểm soát thực thi. |
| Recovery Testing | Kiểm tra khả năng phục hồi dịch vụ và dữ liệu. |

## 4. Môi trường kiểm thử

- MON01
- MGMT01
- WEB01
- APP01
- WIN01
- AZURE01
- Operations Portal
- Prometheus, Grafana, Alertmanager và Ansible

## 5. Công cụ kiểm thử

- Pytest
- Pytest-cov
- Ansible
- Prometheus
- Curl
- Operations Portal

## 6. Tiêu chí chấp nhận

- Kết quả thực tế phù hợp với kết quả mong đợi.
- Các thao tác trái quyền bị từ chối.
- Remediation chỉ thành công khi verification đạt.
- Không thực thi khi chưa được phê duyệt hợp lệ.
- Kết quả và lỗi được ghi nhận để truy vết.
- Các lỗi chưa xử lý được ghi rõ trong Defect Register.

## 7. Phân công

| Thành viên | Trách nhiệm |
|---|---|
| Đỗ Đặng Thái Bảo | Infrastructure và Integration Testing. |
| Nguyễn Thế Gia Bảo | Application, Automated Testing và Code Coverage. |
