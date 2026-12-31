# Khắc phục Approval và Webhook

Ngày sửa: 31/12/2026.

Người thực hiện: Nguyễn Thế Gia Bảo, Application.

Không đổi lịch sử request đã chạy trước đó.

## 1. Separation of Duties

Hiện trạng trước khi sửa: `can_decide()` chỉ kiểm tra Admin, trạng thái PENDING và risk MEDIUM/HIGH. Người tạo request vẫn approve được request của chính mình.

Đã sửa:

- `app/services/approval.py`: `can_decide()` yêu cầu `requester_id != approver_id` khi request có người tạo.
- Backend từ chối cả khi gọi trực tiếp `/automation/approvals/<id>/approve`.
- Nút Approve bị ẩn với người tạo request.
- Tự phê duyệt bị từ chối ghi Audit Log `permission.denied`, lý do `Self-approval is not allowed`.
- Seed thêm tài khoản `admin2` để kiểm thử hai Admin khác nhau.
- Request SYSTEM không có `requester_id` vẫn để Admin khác duyệt theo quyền.

| Test case | Ngày kiểm tra | Expected | Kết quả tự động |
| --- | --- | --- | --- |
| Admin A tạo request và tự approve | 31/12/2026 | Denied | `test_admin_cannot_approve_own_request` |
| Admin A tạo request, Admin B approve | 31/12/2026 | Allowed | `test_second_admin_can_approve_another_admins_request` |
| Operator tạo request MEDIUM, Admin approve | 31/12/2026 | Allowed | `test_operator_medium_request_can_be_approved_by_admin` |
| Operator tạo request HIGH | 31/12/2026 | Denied | `test_operator_cannot_create_high_request` |
| Viewer thực hiện approval | 31/12/2026 | Denied | `test_viewer_cannot_approve` |

## 2. Webhook Authentication

Hiện trạng trước khi sửa: `webhook_token_is_valid()` trả True khi chưa cấu hình token.

Đã sửa:

- Token bắt buộc. Chưa cấu hình thì từ chối.
- Token thiếu hoặc sai: HTTP 401.
- So sánh token bằng `hmac.compare_digest`.
- `.env.example` dùng giá trị mẫu `change-me-webhook-token`. Token thật không ghi vào GitHub, source hoặc log.

Phương thức truyền token, thống nhất với Infra khi cấu hình Alertmanager:

| Mục | Giá trị |
| --- | --- |
| Endpoint | `POST /api/alerts/webhook` |
| Header | `X-Webhook-Token: <token>` hoặc `Authorization: Bearer <token>` |
| Thời điểm áp dụng | Sau khi Portal restart với token mới, Alertmanager phải gửi cùng token |

Phương án khôi phục nếu luồng cảnh báo bị gián đoạn:

1. Kiểm tra Portal và Alertmanager cùng một token. Không mở lại webhook không xác thực.
2. Nếu token lệch, cập nhật Alertmanager cho khớp Portal, rồi gửi lại cảnh báo thử.
3. Nếu Portal chưa có token, đặt token trên máy Portal, restart Flask, rồi cấu hình Alertmanager.
4. Trong lúc webhook bị từ chối, không tạo Incident hoặc Job từ request bị từ chối.

| Test case | Ngày kiểm tra | Expected | Kết quả tự động |
| --- | --- | --- | --- |
| Không có token | 31/12/2026 | HTTP 401/403 | `test_webhook_without_token_is_rejected` |
| Token không hợp lệ | 31/12/2026 | HTTP 401/403 | `test_webhook_with_invalid_token_is_rejected` |
| Token hợp lệ | 31/12/2026 | HTTP 2xx | `test_webhook_with_valid_token_is_accepted`. Live chưa kiểm vì máy Portal chưa đặt token |
| Server chưa cấu hình token | 31/12/2026 | Từ chối webhook | Test tự động và live HTTP 401 |
| Webhook bị từ chối | 31/12/2026 | Không tạo Incident hoặc Job | Live: Alert 16, Incident 126, Job 145 không đổi |

Live ngày 31/12 trên portal local, máy Portal chưa cấu hình token:

| Test case | Ngày kiểm tra | Kết quả live |
| --- | --- | --- |
| Không có token | 31/12/2026 | HTTP 401 |
| Token không hợp lệ | 31/12/2026 | HTTP 401 |
| Server chưa cấu hình token | 31/12/2026 | HTTP 401 |
| Webhook bị từ chối | 31/12/2026 | Không tạo Alert, Incident hoặc Job |

Lab ngày 31/12 vẫn DOWN nên chưa đối chiếu Alertmanager thật. Việc gắn token trên MON01 còn chờ Infra.

## 3. Approval Timeout

Cơ chế trước và sau khi bổ sung:

- `expires_at` được ghi lúc tạo request, mặc định 5 phút.
- `expire_pending()` chuyển PENDING quá hạn sang `APPROVAL_EXPIRED`, ghi `decision_at`, `execution_result=NOT_RUN`, không tạo job.
- `decide()` luôn gọi `expire_pending()` trước khi approve.
- Trước tuần 15, trạng thái chỉ đổi khi có người mở trang Approval, tạo request, hoặc approve.
- Tuần 15 bổ sung vòng nền `approval-expiry` mỗi 15 giây khi Portal đang chạy, và `/healthz` cũng gọi `expire_pending()`. Không cần mở giao diện Approval.

| Điều kiện PASS | Ngày kiểm tra | Kết quả |
| --- | --- | --- |
| Request hết hạn không thể approve | 31/12/2026 | Test tự động |
| Không tạo Job từ request hết hạn | 31/12/2026 | Test tự động |
| Trạng thái và thời điểm hết hạn truy vết được | 31/12/2026 | `APPROVAL_EXPIRED`, `expires_at`, `decision_at`, audit `approval.expired` |

Kiểm tra database khi không mở trang Approval: `test_healthz_expires_pending_requests_without_opening_the_approval_page`.

Live ngày 31/12, portal local, không mở trang Approval trong lúc chờ:

| Mục | Giá trị |
| --- | --- |
| Request | 25, requester `admin`, APP01 `restart_docker_service` |
| Tạo lúc | 18:24 |
| `expires_at` | 18:29:05 |
| Kiểm tra database | 18:30, trước khi mở lại giao diện Approval |
| Trạng thái | `APPROVAL_EXPIRED` |
| `decision_at` | 18:29:06 |
| `job_id` | trống |
| Job trong database | 145, không tăng |
| Approve sau khi hết hạn | HTTP 403 |

Vòng nền đổi trạng thái khoảng 1 giây sau `expires_at`. Không cần mở Portal để hết hạn.

Live SoD ngày 31/12: request 26 do `admin` tạo. Trang của `admin` không có nút Approve. Gọi thẳng `/approve` trả HTTP 403. Audit ghi `Self-approval is not allowed`. `admin2` thấy nút Approve. Không bấm Approve trên lab vì executor đang là Ansible và lab DOWN. Trường hợp Admin B approve được kiểm bằng test tự động.

Lịch sử request id nhỏ hơn 25 giữ nguyên.
