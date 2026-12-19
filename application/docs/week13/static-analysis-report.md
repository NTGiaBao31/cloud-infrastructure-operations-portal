# Báo cáo phân tích tĩnh

Nguyễn Thế Gia Bảo – Application. Ngày 17/12/2026.

Công cụ: Bandit 1.9.4, Python 3.11.8, lệnh `bandit -r app -ll` và một lần đọc thêm mức Low bằng `bandit -r app -l`. Mã đã quét: 8764 dòng. Không có dòng `# nosec`.

## Kết quả dùng làm cổng

`bandit -r app -ll` không ghi issue. `scans/bandit.json` có `"results": []`. High 0, Medium 0. Bước này đạt và được đặt trước deployment trong `.github/workflows/application.yml`.

## Phát hiện đã xử lý trong lần quét này

| Mã | Số lượng trước | Xử lý |
| --- | --- | --- |
| B104 | 7 Medium | Bỏ literal địa chỉ chưa cấu hình. Kiểm tra bằng `is_unspecified_address`. |
| B110 | 2 Low | `authz.py` và `dashboard.py` ghi log thay vì nuốt exception. |

## Phát hiện giữ lại

| Mã | File | Vì sao giữ |
| --- | --- | --- |
| B404 | `app/executors/ansible.py` | Import `subprocess` cho SSH tới controller. |
| B603 | năm lời gọi trong cùng file | `subprocess.run` nhận list, không dùng shell. Host, user và playbook nằm trong allow-list. |

Không có phát hiện High. Không có bind socket trong `app/`.
