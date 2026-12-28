# Kịch bản demo Application

Portal: `http://localhost:5000`. Không ghi mật khẩu trong file này. Lab account nằm sau mục Lab account. Ô Sign in cần click rồi nhấn Space.

Mỗi kịch bản dưới đây giả định lab đã bật lại: MON01, WEB01, APP01, WIN01, AZURE01 trả lời; Prometheus `:9090` và SSH MON01 mở.

## 1. SSO và RBAC

Điều kiện ban đầu: Portal mở. Tenant Entra còn dùng được. Ba tài khoản SSO và ba tài khoản lab còn active.

Thao tác trên Portal:

1. Mở `/login`. Bấm Sign in with Microsoft bằng tài khoản Viewer. Xác nhận menu không có Audit Log và Users.
2. Đăng xuất. Đăng nhập Operator. Xác nhận có Audit Log, không có Users.
3. Đăng xuất. Đăng nhập Admin. Xác nhận có Audit Log, Users, và nút Turn off trên Alerts.

Kết quả mong đợi: mỗi vai trò vào đúng menu. Viewer không chạy remediation. Operator không vào Users. Admin thấy Users.

Infra phối hợp: không cần tạo sự cố. Cần mạng tới Microsoft nếu demo SSO thật. Nếu SSO lỗi, dùng Lab account cùng ba vai trò.

## 2. Monitoring

Điều kiện ban đầu: Prometheus và các exporter đang UP. Dashboard không còn Unreachable hàng loạt.

Thao tác trên Portal:

1. Đăng nhập Viewer hoặc Operator.
2. Mở Dashboard. Chỉ WEB01, APP01, WIN01, MON01, AZURE01.
3. Mở Servers và một trang chi tiết máy.
4. Mở Alerts, xác nhận danh sách tải được.

Kết quả mong đợi: host khỏe hiện Healthy hoặc trạng thái đúng. CPU, RAM, Disk có số khi exporter UP. Backend Prometheus không báo down.

Infra phối hợp: bật lab, xác nhận 5 máy và các target Prometheus UP trước khi vào Dashboard.

## 3. Auto-remediation

Điều kiện ban đầu: Auto-remediation enabled. WEB01 SSH mở, Nginx đang chạy. Không còn incident OPEN chặn `restart_nginx` trên WEB01, hoặc đã thống nhất dùng incident hiện có.

Thao tác trên Portal:

1. Admin xác nhận badge Auto-remediation enabled.
2. Mở Alerts và Incidents, chờ alert WEB01 Nginx down.
3. Mở incident mới, xác nhận job Auto `restart_nginx`.
4. Mở Job, đọc execution, verification, final status.

Kết quả mong đợi: portal tạo Incident, chạy Auto, verification passed, Nginx HTTP 200, incident RESOLVED. Không bấm Run remediation trong kịch bản này.

Infra phối hợp: dừng Nginx trên WEB01 sau khi portal đang theo dõi. Không tắt SSH WEB01. Báo lại khi Nginx đã dừng.

## 4. Manual Remediation

Điều kiện ban đầu: một sự cố LOW đang mở, ví dụ WIN01 exporter down hoặc WEB01 Nginx down khi Auto đang tắt. Nếu dùng WEB01, Admin tắt Auto-remediation trước, giữ monitoring.

Thao tác trên Portal:

1. Operator mở Incident LOW.
2. Bấm Run remediation.
3. Mở Job vừa tạo, đọc mode MANUAL, người chạy, verification.

Kết quả mong đợi: job MANUAL SUCCESS, verification passed, dịch vụ lên. Viewer không thấy nút chạy.

Infra phối hợp: tạo sự cố LOW trên máy đã chọn. Giữ kênh SSH hoặc WinRM mở.

## 5. Approval Workflow

Điều kiện ban đầu: APP01 Docker đang chạy. Không có request MEDIUM đang PENDING.

Thao tác trên Portal:

1. Infra dừng Docker trên APP01.
2. Operator mở Incident `restart_docker_service`, bấm Request Approval.
3. Xác nhận request PENDING, chưa có job chạy playbook.
4. Admin mở Approvals, Approve.
5. Mở Job sinh ra sau khi duyệt.

Kết quả mong đợi: Operator không tự duyệt. Job chỉ chạy sau Approve. Verification đọc trên trang Job.

Infra phối hợp: dừng Docker service trên APP01, giữ SSH APP01. Không reboot máy.

## 6. Verification

Điều kiện ban đầu: vừa có một job Auto hoặc Manual ở kịch bản 3 hoặc 4.

Thao tác trên Portal:

1. Mở trang Job.
2. Đọc execution, verification, final status.
3. Mở Incident liên quan, xem timeline và trạng thái RESOLVED.
4. Nếu cần, mở lại dịch vụ trên Dashboard.

Kết quả mong đợi: SUCCESS chỉ khi verification passed. Nếu verification failed, nói đúng VERIFICATION_FAILED, không gọi là thành công.

Infra phối hợp: xác nhận dịch vụ thật sự lên trên máy, ví dụ HTTP 200 của Nginx WEB01.

## 7. Audit Trail

Điều kiện ban đầu: đã có đăng nhập, approval hoặc job trong buổi demo.

Thao tác trên Portal:

1. Admin hoặc Operator mở Audit Log.
2. Tìm `auth.login`, job, approval, hoặc `auto_remediation.toggled`.
3. Đối chiếu người thực hiện, thời gian và kết quả với trang Job hoặc Approval.

Kết quả mong đợi: mỗi thao tác demo có dòng audit. Viewer không mở được Audit Log.

Infra phối hợp: không cần thao tác thêm. Giữ đồng hồ máy portal đúng giờ.

## Việc không demo

- Không reboot AZURE01 trừ khi hội đồng yêu cầu HIGH và đã có người duyệt.
- Không đóng INC-111 để làm đẹp lịch sử.
- Không tắt Auto-remediation rồi quên bật lại. Kết thúc demo, Admin để Auto-remediation enabled.
