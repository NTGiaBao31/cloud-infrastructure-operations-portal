# Số liệu remediation

Script đọc `instance/portal.db` và `instance/notify.log`, không thêm màn hình trên portal.

```text
.\.venv\Scripts\python.exe application\docs\week13\scripts\export_remediation_metrics.py
```

File chi tiết: `metrics/remediation-metrics.csv`. Mỗi job một dòng, gồm thời điểm nhận alert, incident id, job id, lúc bắt đầu và kết thúc remediation, execution, verification, lúc incident resolved. MTTD là `incident.opened_at` trừ thời điểm alert. MTTR là `incident.resolved_at` trừ thời điểm alert.

File tóm tắt: `metrics/remediation-summary.csv`. Tỷ lệ và thời gian trung bình chỉ tính máy lab WEB01, APP01, WIN01, AZURE01, MON01. Khoảng âm bị bỏ vì mốc alert và incident không cùng một đợt.

Số xuất ngày 17/12:

| Chỉ số | Giá trị |
| --- | --- |
| Job trong database | 139 |
| Job lab | 131 |
| Job lab đã có giờ bắt đầu | 129 |
| Verification passed và final SUCCESS | 48 |
| Tỷ lệ thành công trên job đã chạy | 37.21% |
| Job auto | 81 |
| Tỷ lệ auto trên job lab | 61.83% |
| MTTD trong vòng 1 giờ | 5 mẫu, trung bình 2.0 giây |
| MTTR trong vòng 1 giờ | 0 mẫu |
| Dòng notify.log | 485 |
| Notify accepted | 483 |
| Notify failed | 2 |
| Notify skipped | 0 |

Trung bình MTTD toàn bộ 24 mẫu không âm là khoảng 16.7 ngày, median khoảng 8.2 ngày. Con số đó gồm alert giữ `starts_at` cũ trong khi incident mở sau. Nó không phải thời gian phát hiện của một sự cố vừa xảy ra. Năm mẫu trong vòng một giờ, trung bình 2 giây, là các đợt alert và incident mở sát nhau.

MTTR trong vòng một giờ chưa có mẫu vì các incident resolved gắn với alert có `starts_at` từ nhiều ngày trước. CSV vẫn giữ đủ mốc để Infra lọc theo job id khi đo manual và auto cùng một buổi. Tỷ lệ 37.21% tính cả job verification failed và execution failed trong lịch sử lab, không chỉ các job của tuần 13.
