# Application security audit

Nguyễn Thế Gia Bảo – Application. Ngày 09/12/2026.

Ưu tiên pip-audit. Bandit chỉ đọc mã nguồn, không thay cho CVE của thư viện.

## Phạm vi

`requirements.txt` và các gói đã cài trong `.venv`. Bandit chạy `bandit -r app -ll`, tức mức Medium trở lên. Không quét `.venv`. Không đổi playbook, Risk Matrix, Approval Policy hay hạ tầng.

## pip-audit trước khi sửa

Lệnh: `pip-audit -r requirements.txt`. File: `scans/pip-audit-before.json`.

Công cụ báo 2 dòng cho cùng một lỗ hổng, trên một gói.

| Gói | Phiên bản lúc quét | Mã | Ảnh hưởng | Bản đã sửa |
| --- | --- | --- | --- | --- |
| pytest | 8.4.2 | CVE-2025-71176, GHSA-6w46-j5rx-g56g, PYSEC-2026-1845 | Trên UNIX, thư mục `/tmp/pytest-of-{user}` cho phép người dùng local gây từ chối dịch vụ hoặc có thể nâng quyền. Advisory ghi pytest đến 9.0.2 | 9.0.3 |

Các gói chạy portal không có CVE trong lần quét này: Flask 3.1.3, Flask-SQLAlchemy 3.1.1, Flask-Migrate 4.1.0, Flask-Login 0.6.3, Flask-WTF 1.3.0, WTForms 3.3.2, python-dotenv 1.2.4, requests 2.34.2, msal 1.39.0, cryptography 50.0.2, Jinja2 3.1.6, Werkzeug 3.1.9, urllib3 2.8.0, SQLAlchemy 2.1.10.

## Khắc phục

`requirements.txt` đổi ràng buộc pytest từ `>=8.2.0,<9` thành `>=9.0.3,<10`. Môi trường cài pytest 9.2.0. Lỗ hổng nằm ở công cụ test, không nằm ở process portal. Lab Windows không dùng đường dẫn `/tmp/pytest-of-{user}`, nhưng pin vẫn được nâng vì đó là bản đã sửa trong advisory.

Không gỡ Flask hay requests. Các gói đó không có CVE trong lần quét.

## pip-audit sau khi sửa

File: `scans/pip-audit-after.json`. Kết quả: **No known vulnerabilities found**. pytest trong môi trường là 9.2.0, `vulns` rỗng.

## Bandit

Trước và sau đều 7 phát hiện Medium, test B104, không có High. Cả 7 chỗ là chuỗi `0.0.0.0` dùng làm địa chỉ chưa cấu hình của AZURE01, hoặc là điều kiện từ chối địa chỉ đó. Không có lời gọi bind socket tới mọi interface.

| File | Dòng | Vì sao giữ nguyên |
| --- | --- | --- |
| `app/executors/ansible.py` | 172 | Từ chối IP `0.0.0.0` trước khi đưa vào probe |
| `app/seed.py` | 209 | Hàng minh họa khi AZURE01 chưa có IP |
| `app/services/checks.py` | 289, 302 | Không dựng URL metrics nếu host là `0.0.0.0` |
| `app/services/inventory.py` | 46, 97, 117 | Placeholder và alias bị bỏ qua khi chưa cấu hình |

Không thêm `# nosec` để giấu cảnh báo. Lần quét lại vẫn còn 7 dòng này, và báo cáo ghi chúng là cảnh báo sai loại.
