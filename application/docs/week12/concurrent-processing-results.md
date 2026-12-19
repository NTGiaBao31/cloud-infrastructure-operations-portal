# Concurrent processing

Nguyễn Thế Gia Bảo – Application. Ngày 09/12/2026.

Các case chạy trong `tests/test_week12.py` bằng nhiều thread trên một database SQLite tạm. Executor là mock, nên không gọi playbook trên MON01.

SQLite nhận `PRAGMA busy_timeout=5000` để các lần commit đồng thời chờ khóa ngắn thay vì fail ngay. Nhánh tạo job LOW của một target nằm trong lock theo `server_id`. Lock là `RLock` vì tạo incident cũng lấy cùng khóa. Hai target khác nhau không dùng chung lock.

| Case | Kết quả | Cách kiểm |
| --- | --- | --- |
| APP-REL-01 | Đạt | Ba alert WEB01, APP01, WIN01 cùng lúc đều còn trong database |
| APP-REL-02 | Đạt | Mỗi incident trỏ đúng `server_id` của alert |
| APP-REL-03 | Đạt | Mỗi job một dòng, đúng server và đúng action: `restart_nginx`, `restart_container`, `restart_windows_exporter` |
| APP-REL-04 | Đạt | APP01 trả execution failed. WEB01 vẫn SUCCESS, incident WEB01 resolved, incident APP01 không resolved |
| APP-REL-05 | Đạt | Trong lúc job WEB01 còn `running`, lần gọi thứ hai không tạo job thứ hai. Sau khi job xong vẫn còn đúng một job SUCCESS |

APP-REL-04 không reboot lại target bị fail. Job APP01 có `final_status` khác SUCCESS. Job WEB01 không bị đổi theo job kia.
