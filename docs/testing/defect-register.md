# Defect Register

## 1. Danh sách lỗi

| ID | Phạm vi | Nội dung lỗi | Xử lý / Kết quả | Trạng thái |
|---|---|---|---|---|
| DEF-01 | Application | Manual Remediation trả HTTP 500 khi mất kênh quản trị | Bổ sung exception handling, trả HTTP 302 | Closed |
| DEF-02 | Application | Hai automated test thất bại sau khi cập nhật Incident Lifecycle | Sửa nguyên nhân và chạy lại regression test | Closed |
| DEF-03 | Infrastructure | MEDIUM Risk remediation thất bại do sudo | Job 88 kiểm thử lại thành công | Closed |
| DEF-04 | Integration | HIGH Risk reboot không đạt verification | Job 126 và 127 kiểm thử thành công; tiếp tục theo dõi kết nối Azure | Retested |
| DEF-05 | Infrastructure | Vault Password quá ngắn (CS-01) | Thay mật khẩu, rekey Vault và kiểm tra WIN01 thành công | Closed |
| DEF-06 | Application | Phân loại container down thành Docker Service Down | Đã sửa 16/12. Job 137 `restart_container` verification passed. INC-111 giữ OPEN như lịch sử. Suite 20/12 vẫn 145 passed. Không kiểm thử lại trên hạ tầng. | Retested |
| DEF-07 | Infrastructure | SSH AZURE01 timeout không ổn định | SSH đạt 6/10 lần kiểm tra | Open |
| DEF-08 | Infrastructure | Node Exporter AZURE01 không ổn định | Kết nối đạt 7/10 lần kiểm tra | Open |
| DEF-09 | Application | Mất Monitoring Backend có thể khiến target hiển thị DOWN dù dịch vụ vẫn hoạt động | Đã sửa 17/12. Exporter khi backend down là UNKNOWN. Host còn trả lời probe là Healthy. Hai test backend-down passed trong suite 20/12. Portal không mở lại để xem dashboard. | Retested |

## 2. Quy ước trạng thái

- Closed: Đã xử lý và có kết quả kiểm tra lại.
- Retested: Đã kiểm thử lại thành công nhưng chưa đủ căn cứ đóng lỗi.
- Open: Vấn đề vẫn còn tồn tại.

## 3. Tài liệu đối chiếu

- [Application Week 9](../../application/docs/week09/week-09-application.md)
- [Application Week 11](../../application/docs/week11/week-11-application.md)
- [Application Week 12](../../application/docs/week12/week-12-application.md)
- [Application Week 13](../../application/docs/week13/defect-list.md)
- [Code Coverage](coverage-report.md)
- [Credential Security Audit](../../infrastructure/docs/week11/audit/credential-security-audit.md)
- [Vault Password Remediation](../../infrastructure/docs/week12/security/vault-password-remediation.md)
- [Azure Connectivity](../../infrastructure/docs/week12/testing/azure-connectivity.md)
- [Integration Stability](../../infrastructure/docs/week12/testing/integration-stability-results.md)

## 4. Kết luận

Các lỗi được ghi nhận dựa trên kết quả kiểm
thử thực tế trong quá trình phát triển hệ thống.

Những lỗi chưa được xử lý hoàn toàn tiếp tục
được theo dõi, không thay đổi kết quả kiểm thử
để đạt trạng thái PASS.
