# Phân tích lại M06 – Auto-remediation Success Rate

Ngày xuất: 28/12/2026. Nguồn: `instance/portal.db`. Không xóa job hay incident.

Đây là kết quả phân tích bổ sung ngày 28/12, sau khi hoàn thiện luận văn. Giữ nguyên 36/117 = 30,77%. Không thay số liệu đã chốt trong luận văn.

File chi tiết:

- [remediation-job-details.csv](remediation-job-details.csv)
- [remediation-incident-summary.csv](remediation-incident-summary.csv)

## Định nghĩa cam kết

Trong [product-commitment-and-metrics.md](../../../docs/project-management/product-commitment-and-metrics.md):

M06 = Số sự cố đủ điều kiện auto-remediation được khôi phục và verification thành công / Tổng số sự cố đủ điều kiện × 100%.

Mục tiêu ≥ 90%.

Đơn vị của M06 là Incident. Job là lần chạy. Một incident có thể có nhiều job, kể cả retry.

## 54/135 là số lịch sử theo Job

Báo cáo tuần 13 và `remediation-summary.csv` ghi:

| Chỉ số job | Giá trị |
| --- | --- |
| Job trong database | 145 |
| Job lab WEB01 APP01 WIN01 AZURE01 MON01 | 137 |
| Job lab đã có giờ bắt đầu | 135 |
| `final_status=SUCCESS` và `verification_result=passed` | 54 |
| Tỷ lệ | 54/135 = 40.00% |

Cách tính nằm trong `application/docs/week13/scripts/export_remediation_metrics.py`: đếm job lab có `started_at`, thành công khi SUCCESS và verification passed. Mẫu số 135 gồm job Manual và Auto, job failed, job verification failed. Đây không phải công thức M06.

Giữ nguyên 54/135 để đối chiếu. Không thay số lịch sử này bằng tỷ lệ incident.

Trong 54 job thành công: 37 Auto và 17 Manual. 37 job Auto SUCCESS thuộc 36 incident, vì INC-091 có hai job Auto SUCCESS là 116 và 117.

## Cách tính lại M06

Một incident vào mẫu số khi action là LOW (`restart_nginx`, `restart_container`, `restart_windows_exporter`), hoặc pipeline auto mở incident `blocked` vì kênh quản trị down trước khi gán được action LOW.

Một incident vào tử số khi đã resolved hoặc closed, và có ít nhất một job Auto với verification passed và SUCCESS.

Retry không cộng thêm incident. Job retry vẫn nằm trong CSV job.

Không loại incident thất bại để nâng tỷ lệ.

## Kết quả M06

| Cách tính | Tử số | Mẫu số | Tỷ lệ | So với ≥ 90% |
| --- | --- | --- | --- | --- |
| M06 theo cam kết, đơn vị Incident | 36 | 117 | 30,77% | Chưa đạt |
| Chỉ incident LOW, không gồm 4 incident `blocked` INC-082 đến INC-085 | 36 | 113 | 31.86% | Chưa đạt |
| Chỉ incident đã có job Auto | 36 | 56 | 64.29% | Chưa đạt |
| Số lịch sử theo Job | 54 | 135 | 40.00% | Không dùng làm M06 |

Kết quả thực tế vẫn dưới 90%. Ghi nhận chưa đạt. Kết quả chính thức của lần phân tích bổ sung này là 36/117 = 30,77%.

36 incident thành công: 1, 5, 6, 7, 11, 19, 20, 21, 22, 29, 42, 51, 56, 57, 69, 70, 71, 72, 74, 75, 76, 89, 91, 96, 97, 98, 99, 107, 110, 112, 113, 114, 119, 120, 121, 124.

## Điều kiện đưa vào hoặc loại khỏi mẫu số

Tổng incident trong database: 126.

| Nhóm | Số incident | Vào mẫu số M06 | Lý do |
| --- | --- | --- | --- |
| LOW Auto | 113 | Có | Action đủ điều kiện Auto-remediation |
| `blocked` INC-082 đến INC-085 | 4 | Có | Pipeline auto mở sự cố khi kênh quản trị down. Không phục hồi bằng Auto. Giữ lại, không loại để nâng tỷ lệ. |
| MEDIUM `restart_docker_service` INC-060, 062, 088, 093, 106, 111 | 6 | Không | Cần approval. Không phải Auto-remediation. |
| HIGH `reboot_server` INC-063, 103, 104 | 3 | Không | Cần approval. Không phải Auto-remediation. |

Loại MEDIUM và HIGH vì định nghĩa Auto-remediation, không phải vì chúng thất bại. INC-111 vẫn OPEN và vẫn nằm ngoài M06 vì là MEDIUM.

## Phân loại 117 incident đủ điều kiện

| Outcome | Số incident | Vào tử số |
| --- | --- | --- |
| Auto khôi phục và verification thành công | 36 | Có |
| Management blocked | 50 | Không |
| Auto execution failed | 14 | Không |
| Chỉ Manual khôi phục | 11 | Không |
| Auto verification failed | 6 | Không |

11 incident chỉ Manual: 39, 40, 41, 43, 45, 73, 100, 101, 109, 122, 123. INC-122 và INC-123 là buổi đo Manual tối 20/12 khi Auto bị giữ. Chúng vẫn là sự cố LOW đủ điều kiện, nhưng không được Auto verification thành công.

7 incident đủ điều kiện còn OPEN: 82, 83, 84, 85, 118, 125, 126. Đều thuộc nhóm management blocked. Không đóng để làm đẹp số.

## Phân loại Job

145 job. CSV giữ từng dòng.

| Nhóm | Cách nhận | Số lượng |
| --- | --- | --- |
| Automatic | `trigger_source=auto` hoặc `mode=AUTO` | 86 |
| Manual | `trigger_source` là `manual` hoặc `remediation`, không phải Auto | 59 |
| SUCCESS | `final_status=SUCCESS`, hoặc job cũ succeeded và verification passed | 54 job lab SUCCESS+passed; còn job cũ chưa có `final_status` |
| FAILED | `EXECUTION_FAILED`, hoặc job cũ `status=failed` | 24 `EXECUTION_FAILED` |
| VERIFICATION_FAILED | `final_status=VERIFICATION_FAILED` | 14 |
| MANAGEMENT_BLOCKED | `final_status=MANAGEMENT_BLOCKED` | 1 job. Nhiều incident blocked không tạo job playbook. |
| Retry | `retry_of_job_id` hoặc `attempt>1` | 18 job |
| Controlled Failure | Job tuần 6 dùng playbook lỗi có kiểm soát: 33, 34, 35, 36, 40, 41, 42, 43, 45, 46, 47, 48 | 12 job |

33 job chưa có `final_status`. Phần lớn là job trước khi có incident, gồm seed ngày 01/10 và lần chạy 23/10, 02/11. Chúng không tạo thêm incident M06.

Job seed máy `web-01`, `worker-01` và các tên không thuộc lab không vào 54/135.

## Vì sao chưa đạt 90%

1. Tuần 6 chạy kịch bản lỗi có kiểm soát. Các incident đó ở lại lịch sử: execution failed, retry hết lượt, verification failed.
2. Nhiều incident LOW bị management blocked khi SSH, WinRM hoặc AZURE01 không vào được. Playbook không chạy, Auto không verification được.
3. Một phần sự cố LOW được Manual khôi phục, gồm buổi đo 20/12. M06 chỉ nhận Auto verification thành công.
4. Verification failed không retry. Incident có thể resolved sau vì service restored, nhưng Auto chưa xác nhận phục hồi.
5. Còn incident OPEN khi lab mất kết nối.

Nếu chỉ nhìn 56 incident đã có job Auto, tỷ lệ 64.29% vẫn dưới 90%. Không lấy cách tính này thay công thức cam kết.

## Việc không làm

- Không xóa job failed hay incident blocked.
- Không đổi 54/135 thành 36/117 trên báo cáo tuần 13.
- Không ghi M06 đã đạt.
