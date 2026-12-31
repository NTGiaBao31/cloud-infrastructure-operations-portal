# Đồng bộ SRS, SDD và RTM

Ngày đối chiếu: 31/12/2026.

Chỉ sửa nội dung chưa khớp với code trên GitHub.

| Tài liệu | Vị trí | Ngày cập nhật | Nội dung |
| --- | --- | --- | --- |
| SDD | 10.4 Remediation Logic | 31/12/2026 | Máy `maintenance` bỏ qua Auto-remediation, ghi audit, vẫn nhận cảnh báo. Manual không bị chặn chỉ vì bảo trì |
| SDD | 11.4 | 31/12/2026 | Tách requester và approver. Timeout tự động |
| SDD | 12.2 và 12.3 | 31/12/2026 | Thêm OPEN → RESOLVED, IN_PROGRESS → OPEN, IN_PROGRESS → ACKNOWLEDGED |
| SDD | 13.6 | 31/12/2026 | Webhook bắt buộc token |
| SRS | FR-INV-05 | 31/12/2026 | Bổ sung Maintenance Mode |
| SRS | FR-ALT-01 | 31/12/2026 | Webhook cần token hợp lệ |
| SRS | FR-APR-05 | 31/12/2026 | Người tạo request không tự duyệt |
| SRS | FR-NOT-02 | 31/12/2026 | Mail cảnh báo theo severity. Mail approval gửi Admin hoặc requester |
| RTM | FR-INV-05, FR-ALT-01, FR-APR-05, FR-APR-06, FR-NOT-02, RULE-04 | 31/12/2026 | Mapping yêu cầu, mã nguồn và test |
| DG-06 | Phân quyền | 31/12/2026 | Admin không tự duyệt request của mình |
| DG-07 | Incident state | 31/12/2026 | Sơ đồ đã có OPEN → RESOLVED và IN_PROGRESS → OPEN/ACKNOWLEDGED. Giữ nguyên |

Đối chiếu code:

- Incident: `app/services/incidents.py` `ALLOWED`
- Email: `app/services/notify.py` `_approval_recipients`
- Maintenance: `app/services/remediation.py` `maybe_remediate`
