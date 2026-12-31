# Bảng giờ làm việc tuần 15

Số giờ dưới đây là ước tính theo thời gian làm việc thực tế của từng đầu việc. Không suy giờ từ thời điểm commit. Cách ghi giống bảng phân công chung: ghi rõ `(ước tính)`.

| Ngày | Công việc | Số giờ | Kết quả | Commit |
| --- | --- | --- | --- | --- |
| 30/12 | Kiểm tra lab và portal trước UAT bổ sung | 0,5 giờ (ước tính) | Lab DOWN. Portal DOWN | Hồ sơ tuần 15 |
| 30/12 | Rà soát tác vụ UAT còn thiếu của Viewer, Operator, Admin | 1,5 giờ (ước tính) | Ghi tác vụ phiếu chưa giao. Giữ 8 người, 22/22 | Hồ sơ tuần 15 |
| 30/12 | Lập kế hoạch UAT bổ sung và ghi hạn chế | 1 giờ (ước tính) | Phiếu để trống. Không tổ chức phiên ngày 30/12 | Hồ sơ tuần 15 |
| 30/12 | Soạn giải trình M06, MTTD, MTTR, UAT và phối hợp diễn tập demo | 2 giờ (ước tính) | Giữ M06 36/117. Diễn tập với Infra chưa chạy vì lab tắt | Hồ sơ tuần 15 |
| 30/12 | Viết báo cáo tuần 15, bảng giờ, AI log | 1,5 giờ (ước tính) | Báo cáo ngày 30/12 | `b5b5be4`, `ff3d045`, `cff22bc` |
| 31/12 | Sửa Approval Separation of Duties và thêm `admin2` | 1,5 giờ (ước tính) | Requester không tự duyệt. Test PASS | `712b585`, `c826e32`, `5152b4f` |
| 31/12 | Bắt buộc webhook token, cập nhật test và `.env.example` | 1 giờ (ước tính) | Thiếu token thì HTTP 401. Token thật không ghi GitHub | `712b585`, `c826e32` |
| 31/12 | Kiểm tra Approval Timeout, vòng nền và `/healthz` | 1 giờ (ước tính) | Request hết hạn không tạo Job | `712b585`, `af4fc20` |
| 31/12 | Đồng bộ SRS, SDD, RTM với code | 1,5 giờ (ước tính) | SoD, webhook, incident, email, Maintenance Mode | `5152b4f` |
| 31/12 | Rà soát M02, M03, M06, M07, M08, M31 | 1 giờ (ước tính) | Giữ M06 36/117. Không bổ sung số khi chưa đủ bằng chứng | Hồ sơ tuần 15 |
| 31/12 | Kiểm tra lab, ghi hạn chế UAT bổ sung | 0,5 giờ (ước tính) | Lab DOWN. Không tổ chức phiên mới | Hồ sơ tuần 15 |
| 31/12 | Chạy pytest, Bandit, pip-audit, secret scan và viết hồ sơ tuần 15 | 1,5 giờ (ước tính) | 160 passed. Coverage 79% | `af4fc20`, `30e0d94`, `36485e2` |
| | Slide Application | Để riêng | 7 slide đang làm riêng | |
| | Diễn tập demo với Infra | Chưa chạy | Chờ lab bật | |
| | **Tổng tuần 15** | **14,5 giờ (ước tính)** | Chưa gồm slide và diễn tập | |
