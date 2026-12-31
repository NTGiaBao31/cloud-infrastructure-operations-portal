# UAT bổ sung tuần 15

Ngày rà soát: 31/12/2026.

Giữ nguyên kết quả U01–U08: 8 người, 22/22, 01:28, 0.18, 4.58.

## Tác vụ đề xuất

| Vai trò | Tác vụ đề xuất | Ngày rà soát |
| --- | --- | --- |
| Viewer | Xem Dashboard, kiểm tra trạng thái máy chủ, xem Incident Timeline | 31/12/2026 |
| Operator | Acknowledge Incident, chạy LOW Risk, tạo MEDIUM Request | 31/12/2026 |
| Admin | Phê duyệt yêu cầu của người khác, kiểm tra Audit Log, quản lý Auto-remediation | 31/12/2026 |

Phiếu trống giữ tại [uat-supplement-sheet.md](uat-supplement-sheet.md). Không điền số giả.

## Lab ngày 31/12

| Đích | Ngày kiểm tra | Kết quả |
| --- | --- | --- |
| Ping 8.8.8.8 | 31/12/2026 18:08 | Trả lời |
| Ping MON01, WEB01 | 31/12/2026 18:08 | Timeout |
| Prometheus `:9090` | 31/12/2026 18:08 | DOWN |
| Portal `:5000` | 31/12/2026 18:08 | DOWN |

## Hạn chế

Infra chưa bật lab. Portal đang tắt. Chưa có người tham gia mới. Không tổ chức phiên UAT bổ sung ngày 31/12.

Không lưu mã người tham gia mới, ngày giờ phiên, thời gian hoàn thành, kết quả, số lần hỗ trợ hay phản hồi vì không có phiên thật.

Hạn chế dữ liệu gốc U01–U08 giữ nguyên: không có export Forms, ngày phiên trên phiếu chưa đối chiếu được bằng timestamp độc lập.
