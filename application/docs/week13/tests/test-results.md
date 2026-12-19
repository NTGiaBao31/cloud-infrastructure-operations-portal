# Kết quả kiểm thử tuần 13

Ngày 17/12/2026.

Lệnh:

```text
pytest --cov=app --cov-report=term-missing --cov-report=json:application/docs/week13/scans/coverage.json
```

Công cụ: pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0.

| Chỉ số | Giá trị |
| --- | --- |
| Collected | 145 |
| Passed | 145 |
| Failed | 0 |
| Skipped | 0 |
| Câu lệnh `app` đã chạy | 3945 / 5004 |
| Độ phủ | 79% |

File thô: `scans/coverage.json`. Cache pytest `lastfailed` sau lần chạy này rỗng.

Ba case APP-TST-01 đến APP-TST-03 nằm trong 145. 142 test trước đó không bị đổi assertion.

## Chỗ quan trọng còn phủ thấp

Độ phủ 79% là phủ câu lệnh, không phải mọi nhánh. Các file dưới đây còn nhiều dòng chưa chạy vì cần SSO thật, SSH thật, hoặc trang quản trị ít được gọi trong test:

| File | Phủ | Phần chưa chạy |
| --- | --- | --- |
| `app/services/entra.py` | 32% | Đổi mã Entra và đọc claim khi không có tenant test |
| `app/blueprints/auth.py` | 51% | Nhánh callback lỗi và đăng nhập Microsoft |
| `app/executors/ansible.py` | 55% | SSH thật tới MON01; test mock lệnh này |
| `app/services/liveboard.py` | 62% | Vòng lặp nền ngoài request test |

Các nhánh remediation, runbook, approval và probe đã có test riêng. Tuần này không thêm test Entra vì không có tenant mới và không giả lập token thành công.
