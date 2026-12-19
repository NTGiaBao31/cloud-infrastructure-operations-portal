# Chạy portal tuần 11

Cách chạy giống tuần 10, trong thư mục `application/`.

1. Giữ Ansible, Entra, approval và incident lifecycle của các tuần trước.
2. Kênh quản trị down khi bấm manual phải ra job MANAGEMENT_BLOCKED, không ra HTTP 500.
3. Reboot AZURE01 chỉ tính là xong khi SSH :22, Nginx HTTP 200 và Node Exporter HTTP 200 đều trả lời.
4. `flask run --host 127.0.0.1 --port 5000`.
