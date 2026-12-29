# Báo cáo Tuần 14

Nguyễn Thế Gia Bảo – Application / Integration

Ngày chốt: 29/12/2026.

## Công việc được phân công

- Rà soát kết quả UAT với yêu cầu GVHD.
- Điền số giờ làm việc tuần 13 và tuần 14. Ghi ước tính, không suy từ commit.
- Rà soát Application trước bảo vệ và soạn kịch bản demo.
- Trả lời câu hỏi GVPB về timeline UAT, dữ liệu khảo sát gốc, và M06.
- Rà soát nhật ký AI Application tuần 1–13, bổ sung tuần 14.
- Cập nhật GitHub và báo cáo tuần 14.

Slide Application để sau.

## Kết quả thực hiện

### UAT

Hồ sơ U01–U08 giữ nguyên. Task Success Rate 100% (22/22). Average Completion Time 01:28. Average Assistance 0.18. Average Satisfaction 4.58.

Bản PDF luận văn cuối đã có kết quả UAT ở trang 141, 143 và 165. Bản `KLTN_draft.docx` ngày 23/12 là bản thảo cũ.

GVPB hỏi timeline và dữ liệu gốc. Đối chiếu được:

- 19/12 21:45 kế hoạch 3–5 người, commit `3d54288`.
- Báo cáo tuần 13 tối 20/12 vẫn ghi chưa có người tham gia. Không tìm thấy commit Application lúc 08:34 ngày 21/12.
- 21/12 12:46 công bố 8 người, commit `77afabb`.
- Không có export Google Forms hay Microsoft Forms. Phiếu Markdown được điền ngày 21/12 trong khoảng 12:05–12:42.

Số người tăng từ 3–5 lên 8 vì yêu cầu ngày 21/12 đổi thành cố gắng đủ 10 người. Điền được 8 mã. U09 và U10 không có phiên.

Ngày 18/12, 19/12, 20/12 chỉ nằm trên phiếu, chưa đối chiếu được bằng timestamp độc lập. Không tổ chức phiên bổ sung ngày 28/12 vì lab ngày 27/12 không tới được và không có người tham gia mới.

Giữ nguyên phần giải trình hạn chế dữ liệu UAT: [uat-timeline.md](uat-timeline.md), [uat-raw-data.csv](uat-raw-data.csv), [uat-feedback-and-improvements.md](uat-feedback-and-improvements.md), [uat-review.md](uat-review.md).

IMP-02 công tắc Auto-remediation gắn với góp ý U05, commit `0e06bba`. Các góp ý giao diện khác chưa sửa.

### M06

54/135 = 40.00% là tỷ lệ job lab đã chạy, không phải công thức M06. Giữ số lịch sử đó để đối chiếu.

M06 theo cam kết, đơn vị incident: 36/117 = 30,77%. Mục tiêu ≥ 90%. Chưa đạt.

Đây là kết quả phân tích bổ sung ngày 28/12, sau khi hoàn thiện luận văn. Không thay số đã chốt trong luận văn.

Không loại incident thất bại, blocked, hay controlled failure để nâng tỷ lệ. MEDIUM và HIGH không vào mẫu số vì cần approval, không phải Auto-remediation.

Nguyên nhân chính: kịch bản lỗi tuần 6, kênh quản trị down, verification failed, một phần sự cố LOW chỉ được Manual khôi phục, còn incident OPEN khi lab mất kết nối.

Chi tiết: [m06-remediation-analysis.md](m06-remediation-analysis.md), [remediation-job-details.csv](remediation-job-details.csv), [remediation-incident-summary.csv](remediation-incident-summary.csv).

### Nhật ký AI

Nhật ký Application tuần 1–13 trên GitHub và bản Word đều ghi Cursor (Grok). Gemini Argon 4 chỉ có trên nhật ký Infrastructure tuần 5 và tuần 6 của Đỗ Đặng Thái Bảo. Không gán tên đó cho Application.

Nhật ký tuần 14: [week-14-application-ai.md](../../../docs/ai-usage/application/week-14-application-ai.md). Rà soát: [ai-usage-review.md](ai-usage-review.md).

### Giờ làm việc, demo, rà soát Application

Bảng giờ: [work-hours.md](work-hours.md). Tuần 13: 14 giờ (ước tính). Tuần 14 đến 29/12: 9 giờ (ước tính), chưa gồm slide. Bảng phân công chung: [work-assignment.md](../../../docs/project-management/work-assignment.md).

Kịch bản demo: [demo-script.md](demo-script.md). Lab cần Infra bật lại trước khi demo Monitoring và remediation.

Rà soát 27/12: [application-review.md](application-review.md). Auto-remediation đang bật. INC-111, INC-118, INC-125, INC-126 vẫn OPEN. Không đóng để làm đẹp lịch sử.

Không phát triển thêm chức năng. Không test lại các phần đã đạt.

## GitHub

| Kết quả | Link | Commit |
| --- | --- | --- |
| Hồ sơ tuần 14 trên repo nhóm | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/9714a980f6b88112b26a41e37c67cd74d7a19c75/application/docs/week14 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/9714a980f6b88112b26a41e37c67cd74d7a19c75 |
| Nhật ký AI tuần 14 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/blob/9714a980f6b88112b26a41e37c67cd74d7a19c75/docs/ai-usage/application/week-14-application-ai.md | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/9714a980f6b88112b26a41e37c67cd74d7a19c75 |
| Hồ sơ tuần 14 trên repo cá nhân | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/tree/c89709f24e2857130bb03d172b5ec6bc746b2de2/application/docs/week14 | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/commit/c89709f24e2857130bb03d172b5ec6bc746b2de2 |
| Chốt giờ làm việc, UAT trên PDF luận văn, M06 bổ sung trên repo nhóm | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/tree/46b98d9f9337ef1127f5d1e84064f139d0fe2ad9/application/docs/week14 | https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation/commit/46b98d9f9337ef1127f5d1e84064f139d0fe2ad9 |
| Chốt giờ làm việc, UAT trên PDF luận văn, M06 bổ sung trên repo cá nhân | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/tree/8be79f4bfa8a1627121b21850f7107fb8c08efcc/application/docs/week14 | https://github.com/NTGiaBao31/cloud-infrastructure-operations-portal/commit/8be79f4bfa8a1627121b21850f7107fb8c08efcc |

## Việc còn lại

- Bật lại lab trước buổi demo.
- 7 slide Application.
