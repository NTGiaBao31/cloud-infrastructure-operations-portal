# Defect list

Danh sách lấy từ báo cáo Application tuần 3 đến tuần 13. Không bịa mã lỗi cho tuần không ghi defect. Trạng thái là trạng thái tại 17/12/2026.

| ID | Tuần | Mô tả | Trạng thái |
| --- | --- | --- | --- |
| APP-DEF-11-01 | 11 | Bấm remediation khi kênh quản trị down trả HTTP 500, không tạo job Blocked. Hai test `test_manual_failure_blocked_and_retry_mails` và `test_manual_management_block_does_not_run_the_playbook` fail tại `1ee9c98`. | Đã sửa. `create_job` bắt `RemediationUnavailable`. Suite sau sửa 122 passed. |
| APP-DEF-11-02 | 11 | Reboot AZURE01 xong nhưng verification fail vì portal không đọc được Node Exporter. Job 123 và 125. | Đã sửa tuần 11. Job 126 và 127 verification passed. Không sửa lại. |
| APP-DEF-12-01 | 12 | pytest 8.4.2, CVE-2025-71176. | Đã sửa. Pin `pytest>=9.0.3,<10`. Bản cài 9.2.0. pip-audit 17/12 vẫn không có CVE. |
| APP-DEF-12-02 | 12 | Bandit B104, 7 Medium, do chuỗi địa chỉ chưa cấu hình của AZURE01. | Đã sửa tuần 13. `bandit -r app -ll` không còn Medium. |
| APP-DEF-12-03 | 12 | WinRM trên Host Detail là UP qua MON01, Probe Log vẫn DOWN vì socket từ laptop. | Đã sửa 16/12. Service WinRM đi cùng đường MON01. Audit 1960 là `check.up`. Không sửa lại. |
| APP-DEF-12-04 | 12 | Docker còn active, container stop, portal chọn Restart Docker Service. INC-111, job 132–136, verification failed. | Đã sửa 16/12. Job 137 `restart_container` AUTO, verification passed, INC-112 resolved. Không sửa lại logic. |
| APP-DEF-12-05 | 12 | Cửa sổ ổn định 24 giờ cùng Infra chưa chạy. Mẫu 09/12 chỉ 35 giây. | Còn mở như hạng mục đo, không phải lỗi mã. |
| APP-DEF-13-01 | 13 | Prometheus down làm exporter thành DOWN, host còn trả lời probe vẫn bị coi là sự cố máy. | Đã sửa tuần 13. Exporter lúc backend down là `UNKNOWN`. Host còn trả lời là Healthy. |

INC-111 vẫn OPEN với reason `verification_failed` vì đó là lịch sử các job Docker đã chạy. Không viết lại các job đó.
