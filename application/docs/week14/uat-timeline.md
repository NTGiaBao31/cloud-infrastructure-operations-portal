# Timeline UAT và nguồn dữ liệu

Ngày rà soát: 28/12/2026.

Hồ sơ đã công bố: [docs/user-evaluation](../../../docs/user-evaluation/). File xuất phiếu: [uat-raw-data.csv](uat-raw-data.csv).

## Câu hỏi của GVPB

| Mốc GVPB nêu | Đối chiếu được | Kết luận |
| --- | --- | --- |
| 19/12 lập kế hoạch khảo sát 3–5 người | Commit `3d54288` lúc 19/12/2026 21:45:23 +0700, `docs: add user evaluation plan and task scenarios`. Kế hoạch ghi dự kiến 3–5 người. | Khớp |
| 21/12 lúc 08:34 báo cáo chưa có người tham gia | Không có commit Application lúc 08:34. Báo cáo tuần 13 commit `92cca90` lúc 20/12 21:17 vẫn ghi chưa có người tham gia. File đó trên GitHub đến 28/12 vẫn giữ câu đó. Lúc 21/12 08:35 có commit nhật ký AI Infrastructure `ee909ae`, không phải báo cáo UAT. | Báo cáo tuần 13 đúng là chưa có người tham gia. Không tìm thấy file hay commit đúng 08:34. |
| 21/12 lúc 12:46 công bố kết quả 8 người | Commit `77afabb` lúc 21/12/2026 12:46:19 +0700, `Add anonymized user evaluation results and summary.` | Khớp |
| Chưa có dữ liệu khảo sát gốc để đối chiếu | Không tìm thấy export Google Forms hay Microsoft Forms trên repo, Downloads, Documents, Desktop. Nguồn còn lại là phiếu Markdown do người điều phối điền. | Đúng. Không có file Forms. |

## Timeline thực hiện

Giờ dưới đây lấy từ commit Git và tin nhắn đã lưu. Không suy ra giờ phiên UAT từ các mốc này.

| Thời điểm | Việc đã xảy ra | Minh chứng |
| --- | --- | --- |
| 17/12 | Kịch bản UAT tuần 13 viết xong. Bảng người tham gia để trống. | `application/docs/week13/uat.md` |
| 19/12 21:45 | Kế hoạch evaluation lên GitHub nhóm. Dự kiến 3–5 người. | `3d54288` |
| 20/12 11:56 | Application bắt đầu làm hồ sơ evaluation trên máy local. Vẫn mời 3–5 người. | Hồ sơ `docs/user-evaluation` local |
| 20/12 21:17 | Báo cáo tuần 13 ghi chưa có người tham gia, không điền số giả. | `92cca90` |
| 21/12 11:38 | Nhận yêu cầu báo cáo thực nghiệm. Yêu cầu mới: cố gắng đủ 10 người, tạo Google Form. Hồ sơ lúc đó vẫn trống. | Phiếu local chưa có U01–U08 |
| 21/12 11:40 | Người điều phối ghi sẽ làm 10 người trong ngày 21. | Tin nhắn điều phối |
| 21/12 11:53 | Mở phiếu trống U01–U10 để điền. | `participants.md`, `evaluation-results.md` |
| 21/12 12:05 | Danh sách U01–U08 được lưu. U09 và U10 trống. | `participants.md` |
| 21/12 12:42 | Phiếu tác vụ và khảo sát U01–U08 được lưu. | `evaluation-results.md` |
| 21/12 12:46 | Công bố kết quả 8 người lên GitHub nhóm. | `77afabb` |
| 21/12 13:47 | Bổ sung feedback lúc làm tác vụ. Average Assistance đổi từ 0.14 thành 0.18. | `1d3831a` |
| 21/12 14:39 | Làm IMP-02, công tắc Auto-remediation, theo góp ý U05. | `0e06bba`, `9dc9981` |

Phiếu ghi ngày thực nghiệm 18/12 cho Viewer, 19/12 cho Operator, 20/12 cho Admin. Các ngày đó chỉ nằm trên phiếu. Không có timestamp Google Forms, ảnh từng phiên, hay nhật ký portal gắn với từng mã U01–U08 để đối chiếu độc lập.

Đến 21/12 11:38, hồ sơ evaluation vẫn chưa có người tham gia. Phiếu được điền trong khoảng 12:05–12:42 cùng ngày, rồi công bố lúc 12:46. Báo cáo tuần 13 không được cập nhật sau khi có phiếu, nên vẫn ghi chưa có người tham gia.

## Vì sao số người tăng từ 3–5 lên 8

Kế hoạch 19/12 dự kiến 3–5 người. Ngày 21/12 yêu cầu báo cáo thực nghiệm đổi thành cố gắng đủ 10 người. Phiếu mở sẵn U01–U10. Người điều phối điền được 8 mã. U09 và U10 không có phiên, không điền số.

8 người cao hơn mức 3–5 của kế hoạch gốc, thấp hơn mức 10 của yêu cầu ngày 21/12.

## Nguồn dữ liệu gốc

Đã tìm:

- Google Forms export
- Microsoft Forms export
- File CSV hoặc Excel khảo sát từ 18/12 đến 21/12
- `user-evaluation.zip`

Không có file Forms. Yêu cầu ngày 21/12 có mục tạo Google Form, nhưng không có bản export Form trong hồ sơ.

Nguồn thu thập thực tế còn lại là hai phiếu Markdown:

- `docs/user-evaluation/participants.md`
- `docs/user-evaluation/evaluation-results.md`

[uat-raw-data.csv](uat-raw-data.csv) xuất lại đúng các ô đã điền cho U01–U08. Không thêm người, không thêm điểm, không thêm thời gian.

## Hạn chế

1. Không có dữ liệu Forms gốc để đối chiếu từng câu trả lời.
2. Ngày 18/12, 19/12, 20/12 trên phiếu không kiểm được bằng timestamp độc lập.
3. Phiếu được điền ngày 21/12, sau khi báo cáo tuần 13 đã ghi chưa có người tham gia.
4. Không tổ chức phiên bổ sung ngày 28/12. Lab ngày 27/12 không tới được, và không có người tham gia mới để ghi ngày thực tế.
5. Bản PDF luận văn cuối đã có kết quả UAT ở trang 141, 143 và 165. Bản `KLTN_draft.docx` ngày 23/12 là bản thảo cũ. Hạn chế dữ liệu gốc ở mục 1–4 vẫn giữ.

Không dùng số giả để lấp các hạn chế này.
