# Khai báo sử dụng AI — Tuần 11 (Application)

## Công cụ sử dụng

Cursor (Grok), dùng khi viết code.

## Mục đích sử dụng

Nhờ sửa lỗi HTTP 500 khi kênh quản trị down. Portal phải ghi job Blocked và không gọi Ansible. Giữ cách phát hiện incident của tuần 10. HIGH reboot trên AZURE01 phải qua approval.

Commit code tuần 11: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/cc4b0386889048629681ac21c94e957ae647c3c1.

Commit tuần 10: https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/1ee9c98d7ea88e154ed62d783e4b11e46d18b33f.

## Nội dung AI hỗ trợ

AI gợi ý bắt `RemediationUnavailable` trong `create_job`, rồi để `dispatch` ghi MANAGEMENT_BLOCKED. Không sửa assertion của hai test tuần 8 cho đỡ fail.

## Phần em tự làm

Em chạy lab tối 04/12, chụp 15 ảnh, đối database, và chạy 122 test. Request 13 và 14 fail post-check. Request 17 và job 127 success. Em chịu trách nhiệm về mã nguồn, kết quả test trên lab và nội dung báo cáo này.
