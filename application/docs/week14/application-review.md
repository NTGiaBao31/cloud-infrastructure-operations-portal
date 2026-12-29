# Rà soát Application trước bảo vệ

Ngày kiểm tra: 27/12/2026. Portal chạy tại `http://localhost:5000`. Không chạy lại toàn bộ test suite. Không tạo sự cố mới trên lab.

## Đăng nhập SSO và ba vai trò

Trang đăng nhập có nút Sign in with Microsoft. `/auth/microsoft` chuyển sang `login.microsoftonline.com`. Form Lab account vẫn dùng được khi SSO bật.

Ba tài khoản lab `viewer`, `operator`, `admin` còn active. Ba tài khoản SSO Admin, Operator, Viewer cũng còn active.

| Vai trò | Dashboard, Alerts, Incidents, Servers, Jobs, Approvals | Audit Log | Users | Turn off Auto-remediation |
| --- | --- | --- | --- | --- |
| Viewer | Xem được | 403 | 403 | Không hiện nút |
| Operator | Xem được | 200 | 403 | Không hiện nút |
| Admin | Xem được | 200 | 200 | Hiện nút Turn off |

Viewer vào Dashboard trên trình duyệt: menu không có Audit Log và Users.

## Kết nối Monitoring và Ansible

Ngày 27/12 lab không trả lời từ máy portal:

| Đích | Kết quả |
| --- | --- |
| Ping MON01, WEB01, APP01, WIN01, AZURE01 | Không trả lời |
| `192.168.10.10:9090` Prometheus | Đóng |
| `192.168.10.10:22` Ansible controller | Đóng |
| `192.168.10.10:3000` Grafana | Đóng |
| WEB01 `:80` và `:22` | Đóng |

Dashboard snapshot: `prometheus_available=false`, message `timeout`. Năm máy lab đều Unreachable. KPI: 5 server, 0 online, 5 unreachable, 7 service down, 4 alert firing. Exporter UNKNOWN. Nginx, App, WinRM, Prometheus, Alertmanager, Grafana DOWN. Đây là lab đang tắt, không phải lỗi phân loại host còn trả lời.

`/healthz` trả `{"database":"ok","status":"ok"}`.

Trước buổi demo, Infra cần bật lại MON01 và các máy lab, rồi kiểm tra Prometheus, Grafana và SSH từ portal tới MON01.

## Auto-remediation

`AUTO_REMEDIATION_ENABLED=true` trong môi trường portal. Bảng `app_settings` ghi `auto_remediation_enabled=true`, cập nhật 21/12 07:38 UTC. Trang Alerts của Admin hiện Auto-remediation enabled và nút Turn off. Sau đợt kiểm thử tuần 13 và lần bật tắt ngày 21/12, chức năng đang bật.

## Incident, Approval, Job, Verification

Database còn 145 job, khớp phụ lục luận văn.

| Hạng mục | Hiện trạng |
| --- | --- |
| Job SUCCESS | 54 |
| Job VERIFICATION_FAILED | 14 |
| Job cuối | Job 145 AUTO `restart_nginx` SUCCESS, verification passed |
| Approval PENDING | 0 |
| Approval APPROVED / REJECTED / EXPIRED | 15 / 3 / 6 |
| Incident OPEN | INC-82 đến INC-85 blocked cũ; INC-111; INC-118; INC-125 APP01 `restart_container`; INC-126 WEB01 `restart_nginx` |

INC-111 vẫn OPEN, đúng lịch sử verification failed. INC-118 vẫn OPEN khi AZURE01 mất SSH. INC-125 và INC-126 mở tối 20/12 khi lab mất kết nối, vẫn OPEN. Không đóng và không xóa các incident này.

Job 4 còn RUNNING và job 3 còn QUEUED trên máy seed, không phải lab.

## Dashboard và Audit Log

Dashboard hiện 5 máy lab, 4 alert, backend Prometheus down vì lab tắt. Audit Log có 2313 dòng. Các dòng mới nhất là `auto_remediation.toggled` ngày 21/12 và `auth.login`.

## Đối chiếu số liệu với luận văn đã nộp

Đối chiếu với bản PDF luận văn cuối. Bản `KLTN_draft.docx` ngày 23/12 chỉ dùng để biết bản thảo cũ.

| Số liệu | Luận văn PDF cuối | Hiện tại | Khớp |
| --- | --- | --- | --- |
| Pytest | 145 passed, 0 failed | Không chạy lại suite | Giữ số tuần 13 |
| Coverage | 3.945/5.004 (79%) | Không đo lại | Giữ số tuần 13 |
| Job database | 145 job, 54 SUCCESS, 40,00% | 145 job, 54 SUCCESS | Khớp |
| Auto | 85 job Auto, 62,04% | Không xuất lại CSV | Giữ số tuần 13 |
| INC-111 | OPEN | OPEN | Khớp |
| Job 143, 144, 145 | Manual rồi Auto SUCCESS | Vẫn SUCCESS | Khớp |
| UAT | Trang 141, 143 và 165: 8 người, 22/22, Satisfaction 4,58 | 8 người, 22/22, Satisfaction 4.58 | Khớp |
| Công tắc Auto-remediation | Use case Admin bật tắt tự khắc phục | Đã có trên trang Alerts | Khớp với IMP-02 |

## Lỗi ảnh hưởng demo

Không sửa code trong lần rà soát này. Các điểm cần xử lý trước demo:

1. Bật lại lab. Khi lab tắt, demo Monitoring, Auto-remediation, Manual, Approval và Verification không chạy được.
2. INC-125 và INC-126 đang OPEN trên APP01 và WEB01. Nếu alert cũ còn firing khi lab lên, cần xem portal xử lý incident hiện có trước khi tạo sự cố demo mới.
3. Không dùng INC-111 làm sự cố demo thành công.
