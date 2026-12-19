# Kiểm tra bảo mật tuần 13

Nguyễn Thế Gia Bảo – Application. Ngày 17/12/2026.

Phạm vi là `requirements.txt`, mã trong `app/`, và file đang được Git theo dõi. Không in secret. Không thêm `# nosec`.

## pip-audit

Lệnh: `pip-audit -r requirements.txt --progress-spinner off`. File: `scans/pip-audit.json`.

Kết quả: mọi gói trong báo cáo có `vulns` rỗng và `fixes` rỗng. Không có CVE mới so với lần quét tối 16/12. pytest vẫn là 9.2.0, đã nằm trên bản sửa CVE-2025-71176.

## Bandit

Lệnh cổng chặn của pipeline: `bandit -r app -ll`. File: `scans/bandit.json`.

| Mức | Trước tuần này | Sau khi xử lý |
| --- | --- | --- |
| High | 0 | 0 |
| Medium | 7 (B104, chuỗi địa chỉ chưa cấu hình) | 0 |
| Low | chưa dùng làm cổng chặn | 6 |

Bảy phát hiện Medium tuần 12 là chuỗi dùng làm địa chỉ AZURE01 chưa cấu hình, không phải lệnh bind. Tuần này bỏ chuỗi đó khỏi mã. Địa chỉ trống hoặc unspecified được nhận bằng `ipaddress.ip_address(...).is_unspecified` trong `app/validation.py`. Hàng seed và `LAB_TARGETS` để IP trống khi chưa có `AZURE01_IP`. `bandit -r app -ll` trả về không có issue, exit code 0.

Hai chỗ `except Exception: pass` (audit khi từ chối quyền, và danh sách alert Prometheus trên drawer) được đổi thành ghi log. Hành vi với người dùng giữ nguyên: request vẫn 403, drawer vẫn trả các sự kiện đã có.

Sáu phát hiện Low còn lại đều ở `app/executors/ansible.py`: import `subprocess` và năm lời gọi `subprocess.run` với danh sách tham số, `shell` không bật. Đó là đường SSH tới MON01 cho probe và playbook đã allow-list. Pipeline dùng `-ll` nên các dòng Low này không chặn deployment. Chúng được giữ vì bỏ `subprocess` thì Ansible controller không chạy được.

## Secret scan

Lệnh: `python scripts/secret_scan.py`. Quét file Git đang theo dõi, bỏ qua ảnh và database. Mẫu gồm private key, khóa AWS, token GitHub, token Slack, và gán secret dài từ 12 ký tự. Kết quả: không có mẫu nào. Giá trị khớp không được in ra.
