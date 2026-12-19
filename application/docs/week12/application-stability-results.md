# Application stability

Nguyễn Thế Gia Bảo – Application. Ngày 09/12/2026.

Yêu cầu có một cửa sổ 24 giờ cùng Infra. Lần này mới có mẫu ngắn trên máy portal, cộng với suite tự động. Mẫu không thay cho ca trực 24 giờ. Portal đã tắt sau mẫu.

## Mẫu lúc 20:53–20:54

Process lắng nghe cổng 5000, PID 9192. 30 vòng, mỗi vòng gọi `/healthz` và `/login`.

| Hạng mục | Kết quả |
| --- | --- |
| Application availability | `/healthz` 30/30 trả 200, body database `ok`. `/login` 30/30 trả 200. Lỗi request: 0 |
| API | Không có HTTP 500 trong access log của mẫu. `GET /` trả 302 về login. `GET /json/version` trả 404 vì không có route đó |
| Database | Không có dòng database locked trong log. Số job không đổi, vẫn 127. Không mất alert |
| Background worker | Live board vẫn chạy trong lúc healthz trả 200. Audit ghi `prometheus.unavailable`, rồi `check.down` cho AZURE01 Nginx |
| CPU | 1.02 giây lên 2.78 giây trong khoảng 35 giây tường |
| RAM | Working set 83.6 MB lên 94.2 MB |
| Log | Không có Exception hay Traceback trong log process |

Prometheus trên MON01 không trả lời trong mẫu này. Portal ghi một audit unavailable và tiếp tục phục vụ healthz. AZURE01 Nginx xuống, kênh quản trị không dùng được, nên hệ thống mở INC-108 và không chạy playbook. Đó là dữ liệu mới, không phải cache Healthy cũ.

## Cửa sổ 24 giờ

Ca cùng Infra vẫn cần ghi tiếp các mục trên theo cùng đồng hồ với hạ tầng: số lần healthz lỗi, số 500, thời gian database lock, worker còn sống, CPU/RAM, và exception. Script đọc trạng thái hiện có tại `application/docs/week12/scripts/snapshot_state.py`. Mẫu 35 giây không đủ để kết luận 24 giờ không có rò bộ nhớ.
