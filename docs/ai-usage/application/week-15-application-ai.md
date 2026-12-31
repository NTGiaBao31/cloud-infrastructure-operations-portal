# Nhật ký AI Application – Tuần 15

- Sinh viên: Nguyễn Thế Gia Bảo
- Công cụ: Cursor (Grok)
- Thời gian: 30/12/2026 và 31/12/2026
- Số yêu cầu ghi trong tuần: 2

## Mục đích sử dụng

Ngày 30/12: rà soát tác vụ UAT còn thiếu, ghi hạn chế khi chưa tổ chức được phiên mới, chuẩn bị giải trình bảo vệ, và viết báo cáo tuần 15.

Ngày 31/12: khắc phục Approval Separation of Duties, bắt buộc webhook token, kiểm tra Approval Timeout, đồng bộ SRS/SDD/RTM, rà soát metric, ghi hạn chế UAT, chạy kiểm thử lại, và cập nhật hồ sơ tuần 15.

## Nội dung sử dụng AI

| Thời điểm | Yêu cầu | Việc sinh viên dùng từ kết quả AI |
| --- | --- | --- |
| 30/12 | Rà soát UAT còn thiếu, kiểm tra lab, viết báo cáo tuần 15, giải trình M06 MTTD MTTR UAT | Không điền số UAT giả. Giữ M06 36/117. Tách ngày kiểm tra Infra 27/12 và Application 29/12. Ghi lab 30/12 DOWN nên chưa UAT bổ sung |
| 31/12 | Sửa các vấn đề GVPB đối chiếu mã nguồn ngày 30/12, hoàn thiện tài liệu, kiểm thử lại | Backend chặn tự phê duyệt. Webhook bắt buộc token. Timeout có vòng nền. Không ghi token thật. Giữ lịch sử request cũ. 159 passed. Lab 31/12 DOWN nên chưa UAT bổ sung |

## Phần sinh viên tự thực hiện

- Đối phiếu U01–U08. AI không giả lập người dùng.
- Kiểm tra lab và portal ngày 30/12 và 31/12.
- Đối chiếu `can_decide()`, `webhook_token_is_valid()`, `expire_pending()`, incident lifecycle, email và Maintenance Mode với nhận xét GVPB.
- Điền giờ làm việc dạng ước tính, không suy từ commit.
- Chịu trách nhiệm về số liệu, hạn chế UAT, và nội dung báo cáo.

## Xác nhận

Công cụ tuần 15 là Cursor (Grok). Không dùng Gemini Argon 4 cho phần Application.

**Ngày lập nhật ký:** 31/12/2026

**Người lập:** Nguyễn Thế Gia Bảo
