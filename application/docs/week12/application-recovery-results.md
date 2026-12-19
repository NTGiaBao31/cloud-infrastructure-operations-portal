# Application restart and state recovery

Nguyễn Thế Gia Bảo – Application. Ngày 09/12/2026.

`create_app` gọi `reconcile_interrupted_jobs` trước live board. Hàm chỉ đụng job `queued` hoặc `running` có executor `ansible`, `powershell` hoặc `shell`. Job mock minh họa giữ nguyên. Playbook không được gọi lại. Không ghi SUCCESS. `exit_code` để trống.

Incident đang `in_progress` của job đó trở về trạng thái chờ, reason `application_restart`, `manual_required` bật. Incident đã resolved không bị mở lại và cũng không bị đóng thêm.

| Case | Kết quả |
| --- | --- |
| APP-REL-10 Idle | Server đã lưu còn đúng tên và status sau process mới |
| APP-REL-11 Incident OPEN | Status, action và dòng timeline còn nguyên |
| APP-REL-12 Approval PENDING | Request còn hạn vẫn PENDING, `job_id` trống. Request quá hạn, khi mở `/automation/approvals`, thành APPROVAL_EXPIRED, execution NOT_RUN, không có job reboot |
| APP-REL-13 Job đang chạy | Job ansible `running` thành `failed` / `INTERRUPTED`. Verification skipped. Executor không được gọi. Job mock `running` không bị đổi |
| APP-REL-14 Job đã xong | Job SUCCESS, incident resolved, audit `job.result` còn sau process mới |

Ba job mock trong database lab vẫn là queued hoặc running sau lần mở portal ngắn: job 3 `disk_cleanup`, job 4 `restart_service`, job 8 `restart_container`. Chúng không phải playbook ansible đang chạy, nên đối soát không sửa.
