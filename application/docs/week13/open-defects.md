# Các vấn đề còn tồn tại

## Container Down và Docker Service Down

Đã sửa ngày 16/12, không sửa lại mã trong tuần 13.

Khi Docker active và App `:8080` không trả lời, nguyên nhân là `container_down`, action `restart_container`, risk LOW. Khi Docker inactive, nguyên nhân là `docker_service_down`, action `restart_docker_service`, risk MEDIUM, chỉ tạo approval.

Minh chứng đã có trong báo cáo tuần 12: INC-111 và job 132–136 là lần chọn sai, verification failed. Sau khi nạp logic mới, job 137 AUTO `restart_container` verification passed, INC-112 resolved. Test giữ hành vi này là `test_app_down_keeps_the_container_action_when_docker_is_active` và `test_app_down_selects_docker_only_when_the_service_is_inactive`.

## Monitoring Backend Down và host Down

Đã sửa ngày 17/12.

Trước đây `_collect_host` gán exporter DOWN mỗi khi Prometheus không health. Host còn mở được Nginx hoặc App vẫn thành Degraded hoặc bị ghi trạng thái cảnh báo. Nay:

- Backend down và probe trực tiếp UP: exporter `UNKNOWN`, status `Healthy`, CPU/memory/disk giữ `N/A`. Thẻ monitoring backend vẫn unavailable.
- Backend down và probe trực tiếp fail: exporter `UNKNOWN`, status `Unreachable`. Đó là máy không trả lời, không phải kết luận từ exporter.
- Prometheus lên và target exporter down thì exporter vẫn `DOWN` như cũ.

Test: `test_monitoring_backend_down_leaves_an_answering_host_healthy`, `test_monitoring_backend_down_still_marks_a_silent_host_unreachable`.

## Defect tuần 12 còn mở

APP-DEF-12-01 đến APP-DEF-12-04 đã có minh chứng ở [defect-list.md](defect-list.md). Không sửa lại.

APP-DEF-12-05, mẫu chạy 24 giờ, vẫn chưa đo cùng Infra. Không có số liệu mới cho hạng mục đó.
