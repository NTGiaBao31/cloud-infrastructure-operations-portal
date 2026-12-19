# Cấu hình tuần 11

| Mục | Lab 04/12 |
| --- | --- |
| Management down | Job MANUAL, final MANAGEMENT_BLOCKED, không gọi executor |
| HIGH | `reboot_server` trên AZURE01. Admin request và approve |
| Reboot xong | SSH :22, Nginx HTTP 200, Node Exporter HTTP 200 |
| Timeout approval | 5 phút. Request 11 và request 15 là APPROVAL_EXPIRED, không có job |
| Session cookie | HttpOnly, SameSite Lax. Secure khi chạy production |
