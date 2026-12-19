# Data consistency

Nguyễn Thế Gia Bảo – Application. Ngày 09/12/2026, sau các case reliability và sau mẫu portal.

`consistency_findings()` trong `app/services/recovery.py` báo các lệch sau:

- Job `SUCCESS` mà verification không phải `passed`, hoặc status không phải `succeeded`
- Job hoặc Approval trỏ tới incident hoặc job không còn
- Job và incident khác `server_id`
- Incident resolved mà reason không phải `success` hoặc `service restored`
- Incident resolved mà cờ `verification_failed` còn bật
- Approval `PENDING_APPROVAL`, `REJECTED` hoặc `APPROVAL_EXPIRED` đã có job
- Audit `job.*` trỏ tới job không còn

Trên database tạm của test, một job `VERIFICATION_FAILED` cho danh sách rỗng. Đổi final status của job đó thành SUCCESS thì hàm báo đúng dòng lệch. Case này nằm trong `test_consistency_rejects_success_without_verification`.

Đọc `instance/portal.db` lúc 20:54, không ghi đè lịch sử:

| Kiểm tra | Kết quả |
| --- | --- |
| Job SUCCESS mà verification không passed | 0 dòng |
| Approval PENDING đã có job | 0 dòng |
| Job ansible/powershell/shell còn queued hoặc running | 0 dòng |
| Alert, incident, job, approval, audit | 16 alert, 108 incident, 127 job, 17 approval, 1901 audit |

Bảy incident resolved còn `verification_failed = 1` từ các tuần trước: 10, 14, 15, 18, 25, 30 và 101. Reason của các dòng này là `service restored` hoặc, với 101, `success`. Em không sửa các hàng lịch sử. Code mới xóa cờ này khi một job manual sau đó thành SUCCESS. INC-103 của tuần 11 đã ở reason `success` và cờ đã tắt.

INC-108 mở lúc 20:53 trong mẫu ổn định: AZURE01, `restart_nginx`, OPEN, reason `management_channel_unavailable`, không có job. Liên kết alert 16 còn đúng server 11. Không có job SUCCESS gắn incident này.

Không thấy approval trái trạng thái, không thấy job SUCCESS khi verification failed, và không thấy audit job trỏ tới job đã mất trong nhóm đang queued hoặc running.
