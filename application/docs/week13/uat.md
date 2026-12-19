# User acceptance testing

Phiên người dùng thật chưa chạy trong ngày 17/12. Bảng thời gian, tỷ lệ thành công và phản hồi để trống cho đến khi Admin, Operator hoặc Viewer thao tác. Chưa đổi UI theo phản hồi vì chưa có phản hồi.

Tài khoản lab dùng user sẵn có. Mật khẩu không ghi trong kịch bản này. Ô Lab account nằm sau mục “Lab account”. Ô Sign in cần click để nhận focus. Phím Space gửi form. Enter trên ô mật khẩu không gửi form.

## Viewer

1. Đăng nhập bằng tài khoản viewer.
2. Mở Dashboard, một host, danh sách alert.
3. Xác nhận không có nút chạy remediation hoặc approve.
4. Thử mở Audit Log. Kỳ vọng bị từ chối.

## Operator

1. Đăng nhập bằng tài khoản operator.
2. Mở một incident LOW, ví dụ Restart Nginx hoặc Restart container. Xác nhận nút chạy remediation, không phải Request Approval.
3. Mở incident MEDIUM Restart Docker. Bấm Request Approval. Kỳ vọng approval PENDING và chưa có job.
4. Xác nhận Operator không approve được request đó và không request được reboot HIGH.

## Admin

1. Đăng nhập bằng tài khoản admin.
2. Mở approval MEDIUM mà Operator vừa tạo. Approve. Kỳ vọng một job được tạo sau quyết định.
3. Mở incident HIGH reboot. Request approval rồi approve bằng admin. Không approve hộ nếu muốn giữ request để người khác xem.
4. Đọc job: execution, verification, final status. Không đánh dấu success khi verification failed.

## Phiếu ghi

| Vai trò | Người thực hiện | Tác vụ | Bắt đầu | Xong | Thành công | Phản hồi |
| --- | --- | --- | --- | --- | --- | --- |
| Viewer | | Xem dashboard và bị chặn remediation | | | | |
| Operator | | Request approval MEDIUM | | | | |
| Admin | | Approve và đọc kết quả job | | | | |
