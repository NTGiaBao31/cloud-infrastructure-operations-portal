# Khai báo sử dụng AI — tuần 12

Công cụ: Cursor (Grok), dùng khi viết code.

Mục đích: Nhờ kiểm tra portal khi nhiều alert tới cùng lúc, khi phụ thuộc lỗi, và khi process khởi động lại. Job đang chạy không được ghi SUCCESS sau restart. pip-audit dùng để tìm CVE của thư viện.

Commit code: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/435678f350e006d2a818a22918d8e66376b18d67.

AI gợi ý nâng pytest lên bản đã sửa CVE-2025-71176 và không ghi SUCCESS cho job ansible bị cắt giữa chừng.

Phần em tự làm: Em SSH vào MON01 tối 16/12, đọc hash playbook, đo file vault 33 byte mà không in mật khẩu, kiểm tra lại SSH AZURE01, chụp 18 ảnh, đối database, và chạy lại pip-audit. INC-111 vẫn OPEN. Em chịu trách nhiệm về mã nguồn, kết quả test trên lab và nội dung báo cáo này.
