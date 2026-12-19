# Coding convention

Quy ước này mô tả cách mã portal đang được viết. UI để tiếng Anh. Báo cáo tuần để tiếng Việt.

## Cấu trúc

- `create_app` trong `app/__init__.py` là nơi khởi tạo Flask, database và blueprint.
- Route nằm trong `app/blueprints`. Quyết định remediation, probe và phân loại nằm trong `app/services`.
- Playbook production không bị sửa từ portal. Executor chỉ gọi playbook đã có trong allow-list.
- Secret, mật khẩu demo và khóa Ansible không được commit, không được in trong log hoặc báo cáo.

## Phân loại sự cố

- Một `RUNBOOK_MAP` dùng chung cho auto, manual và retry. Risk nằm trên runbook của action, không gán riêng theo từng test.
- `container_down` chỉ giữ action `restart_container` khi Docker đang active. Docker inactive thì map sang `restart_docker_service`.
- Không có probe Docker thì không được coi là Docker down. Trạng thái đọc từ probe cùng tên, hoặc từ `systemctl is-active` trên MON01.
- Alert không khớp runbook thì mở incident điều tra, không chạy playbook.
- LOW tự chạy sau pre-check. MEDIUM và HIGH chờ approval đúng policy hiện có.

## Trạng thái máy

- Probe dịch vụ trả lời được thì máy không bị đánh Down chỉ vì Prometheus không trả lời.
- Exporter lúc backend down là `UNKNOWN`, không phải `DOWN`.
- Máy thực sự không trả lời probe trực tiếp thì vẫn `Unreachable`.
- Kênh quản trị down chặn thực thi, không chặn việc mở incident.

## Kiểm thử

- Test mới thêm vào file hiện có hoặc file tuần mới. Không viết lại assertion của test cũ cho đỡ fail.
- Fixture `seeded` dùng database tạm. `AUTOMATION_EXECUTOR` trong test là `mock`, trừ case cố tình kiểm Ansible.
- Không hard-code kết quả verification thành passed.

## Định dạng

- Hàm và biến dùng snake_case. Hằng dùng UPPER_SNAKE.
- Một hàm làm một việc có thể đặt tên được. Comment chỉ giải thích điều kiện không hiện trên tên hàm.
- Thay đổi UI phải đi cùng hành vi đã kiểm được, không chỉ đổi chữ trên template.
