# Ngày kiểm tra tuần 14 và tuần 15

Mỗi bảng dưới đây ghi đúng người kiểm tra và ngày kiểm tra. Không trộn kết quả Infra ngày 27/12 với kết quả Application ngày 29/12.

## Phân biệt hai lần kiểm tra tuần 14

| Hạng mục | Người kiểm tra | Ngày kiểm tra | Kết quả đã ghi | Nguồn |
| --- | --- | --- | --- | --- |
| AZURE01 VM, NIC, public IP, NSG, dịch vụ nội bộ | Infra, Đỗ Đặng Thái Bảo | 27/12/2026 | VM Running. Public IP `20.243.24.91`. NSG cho phép TCP 22 và 9100 từ MON01. SSH, Nginx, Node Exporter active trên VM | `infrastructure/docs/week14/azure/azure-connectivity-analysis.md` trên nhánh `infra` |
| Kết nối TCP MON01 tới AZURE01 | Infra | 27/12/2026 | SSH 9/10, Node Exporter 8/10. DEF-07 và DEF-08 vẫn Open | Cùng file Azure ngày 27/12 |
| M05 cửa sổ 4 giờ | Infra | 27/12/2026 | 5.760/5.760 mẫu, 100%. M05 vẫn Pending vì chưa đủ 24 giờ | `infrastructure/docs/week14/monitoring/monitoring-availability.md` |
| Portal, SSO, RBAC, Auto-remediation | Application, Nguyễn Thế Gia Bảo | 27/12/2026 | Portal chạy. RBAC đúng. Lab không trả lời từ máy portal | `application/docs/week14/application-review.md` |
| Lab, portal, M05, Azure Portal từ máy Application | Application | 29/12/2026 | Lab DOWN. Portal DOWN. Azure Portal dừng ở trang Sign in. M05 chưa xác nhận | `application/docs/week14/lab-check-2026-12-29.md` |

Ngày 27/12 Infra vào được Azure Portal và đo Monitoring 4 giờ trên lab đang chạy. Ngày 29/12 Application kiểm tra từ laptop thì lab và portal đã tắt, Azure Portal dừng ở trang đăng nhập. Hai kết quả thuộc hai ngày và hai máy kiểm tra khác nhau. Không lấy kết quả 27/12 để nói lab ngày 29/12 vẫn chạy. Không lấy kết quả 29/12 để phủ nhận lần kiểm tra Infra ngày 27/12.

## Kiểm tra Application tuần 15

| Hạng mục | Người kiểm tra | Ngày kiểm tra | Kết quả |
| --- | --- | --- | --- |
| Lab và portal trước UAT bổ sung | Application | 30/12/2026 | Lab DOWN. Portal DOWN. Chưa tổ chức UAT bổ sung |
| Rà soát tác vụ UAT còn thiếu | Application | 30/12/2026 | Phiếu U01–U08 vẫn thiếu các tác vụ tuần 15. Không điền số mới |
| Lab và portal trước UAT bổ sung | Application | 31/12/2026 | Lab DOWN. Portal DOWN. Chưa tổ chức UAT bổ sung |
| Sửa Approval, Webhook, Timeout theo GVPB | Application | 31/12/2026 | Code và test tự động. Lab DOWN nên chưa đối chiếu Alertmanager thật |
| Rà soát M02, M03, M06, M07, M08, M31 | Application | 31/12/2026 | Giữ M06 36/117. Không bổ sung số khi chưa đủ bằng chứng |

M06 giữ kết quả phân tích bổ sung ngày 28/12: 36/117 = 30,77%. Tuần 15 không tính lại.
