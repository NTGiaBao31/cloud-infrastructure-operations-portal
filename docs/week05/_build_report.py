"""Week 5 Word report. Pass the docs commit SHA to fill screenshot links."""

import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

TEMPLATE = Path(r"c:\Users\Gia Bao\Downloads\week-04-application.docx")
SHOTS = Path(r"E:\kltn-nhom\application\docs\week05\screenshots")
OUTS = [
    Path(r"E:\kltn-nhom\application\docs\week05\week-05-application.docx"),
    Path(r"E:\KLTN\docs\week05\week-05-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-05-application.docx"),
]
REPO = "https://github.com/Cucbong30/cloud-infrastructure-monitoring-automation"
CODE = "a7a65e96e9265517fad7cac7c136f9e1f0825bf4"
WEEK4 = "aecb279c07407ae612b4b9476fec702ddeaa1eaf"
WEEK4_DOCS = "64b6de060eb31a7b09230cf36afa0e88b6673969"
DOCS = sys.argv[1] if len(sys.argv) > 1 else ""


def commit(sha):
    return f"{REPO}/commit/{sha}"


def blob(sha, path):
    return f"{REPO}/blob/{sha}/{path}"


def tree(sha, path):
    return f"{REPO}/tree/{sha}/{path}"


def clear(document):
    body = document.element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def add(document, text, style="Normal"):
    paragraph = document.add_paragraph(text, style=style)
    for run in paragraph.runs:
        run.font.size = Pt(12)
    return paragraph


def table(document, headers, rows):
    grid = document.add_table(rows=1 + len(rows), cols=len(headers))
    grid.style = "Table Grid"
    for index, header in enumerate(headers):
        grid.rows[0].cells[index].text = header
    for r_index, row in enumerate(rows, start=1):
        for c_index, value in enumerate(row):
            grid.rows[r_index].cells[c_index].text = value
    document.add_paragraph("")


def picture(document, name, caption):
    add(document, caption)
    path = SHOTS / name
    document.add_picture(str(path), width=Inches(9.0))
    document.add_paragraph("")


def main():
    document = Document(str(TEMPLATE))
    clear(document)
    add(document, "Báo cáo Tuần 5", "Title")
    add(document, "Nguyễn Thế Gia Bảo – Application / Integration")

    add(document, "Công việc được phân công", "Heading 1")
    for line in [
        "Từ alert, gợi ý đúng remediation action theo server và service.",
        "Pre-check trước khi tạo job, để biết target còn quản lý được không.",
        "Management channel down thì không Execute, ghi lý do blocked, không gọi playbook.",
        "Sau Ansible phải verification, không nhận Success chỉ vì exit code 0.",
        "Job Detail đủ server, action, trigger, thời gian, exit code, output và verification.",
        "Liên kết Alert với Job, và Retry tạo job mới khi job cũ failed.",
        "Audit thêm remediation.blocked, remediation.verified, remediation.failed.",
    ]:
        add(document, line, "List Bullet")

    add(document, "Kết quả thực hiện", "Heading 1")
    add(document, "Tuần này em nối nốt phần xử lý khi remediation không nên chạy, hoặc chạy xong nhưng service chưa thực sự lên. Portal vẫn không tự gọi playbook, vì AUTO_REMEDIATION_ENABLED em để false. Alert chỉ gợi ý một action trong allow-list. NginxDown, service_down hoặc InstanceDown trên WEB01 thì gợi ý Restart Nginx. container_down hoặc service_down trên APP01 thì gợi ý Restart container, container cố định là app01-web. WindowsExporterDown, service_down hoặc InstanceDown trên WIN01 thì gợi ý Restart Windows Exporter. Operator hoặc admin bấm thì job mới được tạo.")
    add(document, "Trước khi tạo job, portal hỏi MON01 cổng điều khiển còn mở không, vì Ansible chạy trên MON01 192.168.10.10, không chạy trên laptop. WEB01 kiểm tra SSH 192.168.10.11 cổng 22. APP01 kiểm tra SSH 192.168.10.12 cổng 22. WIN01 kiểm tra WinRM 192.168.10.13 cổng 5985. Trạng thái này hiện riêng, dạng SSH UP, SSH DOWN, WinRM UP hoặc WinRM DOWN. SSH tắt không kéo WEB01 hay APP01 thành Unreachable. Hai máy vẫn Healthy nếu Node Exporter và dịch vụ còn UP. WIN01 khác một chỗ: WinRM vừa là đường Ansible vừa là service check, nên Windows Exporter còn UP mà WinRM tắt thì host là Degraded, không phải Unreachable.")
    add(document, "Cổng down thì không tạo execution job và không gọi ansible-playbook. Portal hiện Remediation unavailable, reason kiểu APP01 management channel SSH :22 is down, và nói playbook was not started. Audit ghi remediation.blocked. Cổng lên lại thì có một dòng mới, Remediation available, action đó chạy được. Dòng cũ không bị sửa. Mỗi lần tắt hoặc bật có giờ của lần đó.")
    add(document, "Tối 23/10, khoảng 21:20, em gặp lỗi cần giữ trong báo cáo. APP01 lúc đó vẫn Healthy, Node Exporter :9100 và App :8080 đều UP, nhưng SSH từ MON01 không tới 192.168.10.12. Portal chưa chặn nên vẫn tạo job restart_container. Ansible fail ở tầng kết nối: No route to host, recap unreachable=1, failed=0. Đó là job vô ích. Em không xóa.")
    add(document, "Tối 30/10 em tắt SSH trên APP01 trong lúc exporter và ứng dụng còn chạy. Portal vẫn để APP01 Healthy, hiện SSH DOWN, và chặn restart_container trước khi gọi Ansible. Log ghi 20:53 SSH up, Remediation available, rồi 20:54 SSH down, Remediation unavailable. Em bật SSH lại lúc 21:02 thì dòng mới nói Restart container can run. Em chạy thử, được job 20 lúc 21:09, năm giây, exit code 0, verification Passed, chi tiết App :8080 is up (250 ms). Audit có job.request, remediation.verified và job.result status succeeded. Stderr chỉ cảnh báo laptop không mở được /home/bong/.ssh/id_ed25519. Cảnh báo đó không làm job fail, vì MON01 vẫn chạy playbook.")
    add(document, "Cùng tối em tắt WinRM trên WIN01. Windows Exporter còn sống nên máy không thành Unreachable. Portal ghi Degraded, WinRM DOWN, Remediation unavailable, action restart_windows_exporter, playbook was not started. Bật WinRM lại thì host về Healthy và dòng sau nói Restart Windows Exporter can run.")
    add(document, "WEB01 em làm cùng quy tắc với restart_nginx. Alert NginxDown số 8 đang firing thì gợi ý Restart Nginx và gắn job. Job 18 có trigger remediation từ alert đó, result Blocked, exit code trống vì playbook không chạy, reason WEB01 management channel SSH :22 is down. Audit của job có job.result, remediation.blocked và job.request. Em bấm Retry. Portal tạo job 19, không sửa job 18. Lúc retry cổng vẫn down nên job 19 cũng Blocked.")
    add(document, "Em tách service down khỏi management down. App :8080 tắt mà exporter còn UP thì APP01 là Degraded. Nếu cùng lúc SSH cũng tắt, log có cả probe App :8080 is DOWN và dòng Remediation unavailable. Hai việc này không bị gộp thành một câu Unreachable.")
    add(document, "Job Detail em để server, action, trigger, giờ bắt đầu, giờ kết thúc, thời lượng, exit code, stdout, stderr và verification. Success chỉ khi post-check thấy service lên. Exit code 0 mà dịch vụ không trả lời thì là Verification Failed, audit remediation.failed, không phải Success. Ảnh ngày 28/10 còn chữ UTC+7. Portal hiện tại chỉ hiện giờ đã cộng bảy tiếng, không in hậu tố đó.")

    add(document, "Kết quả trên GitHub", "Heading 1")
    add(document, "Code pre-check và verification nằm ở commit a7a65e9 trên nhánh application. Ảnh và báo cáo tuần 5 nằm ở application/docs/week05. Bảng dưới ghi link tree, link file và link commit.")
    code = commit(CODE)
    rows = [
        ["Code tuần 5", "Block remediation when SSH or WinRM is down, then verify the service actually returned.", tree(CODE, "application"), code],
        ["Pre-check SSH và WinRM", "Probe the management port from MON01 and refuse when it is down.", blob(CODE, "application/app/services/checks.py"), code],
        ["Không tạo job khi kênh down", "Block before enqueue, then verify the service after Ansible.", blob(CODE, "application/app/services/automation.py"), code],
        ["Hỏi cổng từ MON01", "Open the allow-listed management port from 192.168.10.10.", blob(CODE, "application/app/executors/ansible.py"), code],
        ["Log up và down", "Record a new line each time a check changes.", blob(CODE, "application/app/services/checklog.py"), code],
        ["Gợi ý action", "Map each alert to one allow-listed remediation.", blob(CODE, "application/app/services/remediation.py"), code],
        ["Nhãn Success, Failed, Blocked", "Label the job from verification, not from the exit code alone.", blob(CODE, "application/app/presentation.py"), code],
        ["Job Detail", "Show server, action, trigger, output, exit code and verification.", blob(CODE, "application/app/templates/automation/detail.html"), code],
        ["Alert gắn job", "Suggested action, blocked notice, and links to the jobs.", blob(CODE, "application/app/templates/alerts/list.html"), code],
        ["Cột verification và retry", "Store stderr, verification, block reason and retry_of_job_id.", blob(CODE, "application/migrations/versions/b7e2a91c4d08_job_verification_and_retry.py"), code],
        ["Test chặn SSH", "SSH down does not create a job and does not start the playbook.", blob(CODE, "application/tests/test_automation.py"), code],
        ["Test log up/down", "A return to up writes a new check line.", blob(CODE, "application/tests/test_checklog.py"), code],
        ["Allow-list tuần 4", "Connect portal jobs to the MON01 Ansible allow-list.", tree(WEEK4, "application"), commit(WEEK4)],
        ["Ảnh ba job tuần 4", "Add the week 4 jobs report, AI note, and lab screenshots.", blob(WEEK4_DOCS, "application/docs/week04/screenshots/02-three-playbooks-success.png"), commit(WEEK4_DOCS)],
    ]
    shots = [
        ("Thư mục tuần 5", "application/docs/week05", "Add the week 5 failure-handling report and lab screenshots."),
        ("Lỗi 23/10 giữ lại", "application/docs/week05/screenshots/08-app01-bug-no-precheck.jpg", "APP01 Healthy, restart_container already ran, No route to host."),
        ("APP01 Healthy, SSH DOWN", "application/docs/week05/screenshots/09-app01-healthy-ssh-down.jpg", "Remediation unavailable, playbook was not started."),
        ("SSH APP01 lên lại", "application/docs/week05/screenshots/11-app01-ssh-restored.jpg", "Remediation available, Restart container can run."),
        ("Job 20 Success", "application/docs/week05/screenshots/12-job20-verification-success.jpg", "Verification Passed, App :8080 is up."),
        ("Audit job 20", "application/docs/week05/screenshots/15-job20-audit-verified.jpg", "remediation.verified."),
        ("WIN01 WinRM down", "application/docs/week05/screenshots/10-win01-degraded-winrm-down.jpg", "Host Degraded, remediation unavailable."),
        ("WIN01 WinRM lên lại", "application/docs/week05/screenshots/13-win01-winrm-restored.jpg", "WinRM UP, Restart Windows Exporter can run."),
        ("App down và SSH down", "application/docs/week05/screenshots/14-app01-degraded-app-and-ssh.jpg", "Two separate log lines."),
        ("WEB01 blocked", "application/docs/week05/screenshots/16-web01-blocked-audit.jpg", "remediation.blocked for restart_nginx."),
        ("Alert gắn job", "application/docs/week05/screenshots/05-alert-job-link.png", "NginxDown linked to job 18 and job 19."),
        ("Job Detail blocked", "application/docs/week05/screenshots/02-blocked-job-detail.png", "Job 18 blocked, exit code empty."),
        ("Retry thành job mới", "application/docs/week05/screenshots/04-retry-new-job.png", "Job 19 retries job 18."),
        ("Audit job 18", "application/docs/week05/screenshots/03-audit-blocked.png", "job.result, remediation.blocked, job.request."),
    ]
    if DOCS:
        docs_commit = commit(DOCS)
        for label, path, message in shots:
            kind = tree if path.endswith("week05") else blob
            rows.append([label, message, kind(DOCS, path), docs_commit])
    table(document, ["Kết quả", "Commit message", "Link", "Commit"], rows)

    add(document, "Luồng đã kiểm tra", "Heading 1")
    for line in [
        "APP01 còn Healthy, SSH :22 down: không gọi restart_container, audit remediation.blocked, reason APP01 management channel SSH :22 is down.",
        "APP01 SSH lên lại: job 20 Success, exit code 0, verification Passed vì App :8080 is up.",
        "WIN01 Windows Exporter còn UP, WinRM :5985 down: host Degraded, remediation unavailable.",
        "WEB01 NginxDown: job 18 Blocked. Retry tạo job 19, không sửa job 18.",
        "Job 23/10 21:20 được giữ: APP01 Healthy nhưng Ansible đã chạy và No route to host.",
    ]:
        add(document, line, "List Bullet")

    add(document, "Ảnh test case", "Heading 1")
    picture(document, "08-app01-bug-no-precheck.jpg", "Lỗi giữ lại, 23/10 khoảng 21:20. APP01 vẫn Healthy nhưng portal đã chạy restart_container. Ansible báo No route to host tới 192.168.10.12 cổng 22, recap unreachable=1, failed=0. Em không xóa job này.")
    picture(document, "09-app01-healthy-ssh-down.jpg", "Sau khi sửa, tối 30/10. APP01 All checks OK, Healthy, SSH DOWN. 20:53 SSH up và Remediation available. 20:54 SSH down, reason APP01 management channel SSH :22 is down, playbook was not started. Exporter và App vẫn up.")
    picture(document, "11-app01-ssh-restored.jpg", "21:02 cùng tối, SSH của APP01 lên lại. Dòng mới nói Remediation available và Restart container can run. Dòng down lúc 20:54 vẫn còn bên dưới.")
    picture(document, "12-job20-verification-success.jpg", "Job 20, 21:09. restart_container trên APP01, trigger manual, Result Success, năm giây, exit code 0. Verification Passed vì App :8080 is up (250 ms), không phải chỉ vì Ansible trả về 0.")
    picture(document, "15-job20-audit-verified.jpg", "Phần dưới job 20. Stdout là play Recover app container. Stderr chỉ cảnh báo file key trên MON01 không có ở laptop. Audit có job.result succeeded, remediation.verified và job.request.")
    picture(document, "10-win01-degraded-winrm-down.jpg", "WIN01 Degraded, WinRM DOWN. Windows Exporter còn số liệu nên máy không thành Unreachable. Remediation unavailable, restart_windows_exporter, playbook was not started. Phía trên là lần WinRM còn up.")
    picture(document, "13-win01-winrm-restored.jpg", "WIN01 về Healthy, WinRM UP. Dòng mới nói Restart Windows Exporter can run. Dòng down vẫn nằm trong log.")
    picture(document, "14-app01-degraded-app-and-ssh.jpg", "App :8080 down và SSH down là hai việc khác nhau. APP01 Degraded. Probe ghi App :8080 is DOWN. Dòng management riêng ghi Remediation unavailable vì SSH :22 down.")
    picture(document, "16-web01-blocked-audit.jpg", "WEB01 vẫn Healthy. Log có remediation.blocked, reason WEB01 management channel SSH :22 is down, playbook was not started, và các job restart_nginx failed lúc chưa chặn được.")
    picture(document, "05-alert-job-link.png", "Alert NginxDown gợi ý Restart Nginx và gắn Job 19 Blocked với Job 18 Blocked. Cột trái bị cắt vì bảng rộng.")
    picture(document, "02-blocked-job-detail.png", "Job Detail của job 18. Server WEB01, action restart_nginx, trigger remediation từ NginxDown #8, Result Blocked, exit code trống, verification blocked.")
    picture(document, "04-retry-new-job.png", "Retry. Job 19 là job mới, retry of job 18, cùng alert #8. Job 18 không bị sửa. Cổng vẫn down nên job mới cũng Blocked.")
    picture(document, "03-audit-blocked.png", "Audit job 18. job.result status blocked, remediation.blocked với reason SSH :22 down, và job.request. Stdout với stderr trống vì playbook không chạy.")

    add(document, "Khai báo sử dụng AI", "Heading 1")
    add(document, "Công cụ: Cursor (Grok), dùng khi viết code.")
    add(document, "Mục đích: Nhờ làm pre-check SSH cổng 22 cho WEB01 và APP01, WinRM cổng 5985 cho WIN01, chặn remediation khi kênh down, verification sau Ansible, Job Detail, liên kết Alert với Job, Retry bằng job mới, và audit remediation.blocked, remediation.verified, remediation.failed.")
    add(document, "Commit code tuần 5: " + code + ". Commit này có trailer Co-authored-by: Cursor <cursoragent@cursor.com>.")
    add(document, "AI gợi ý hỏi cổng management từ MON01 trước khi gọi playbook. Cổng down thì không tạo job, reason dạng APP01 management channel SSH :22 is down, và không đổi WEB01 hay APP01 thành Unreachable chỉ vì SSH down.")
    add(document, "AI gợi ý Success chỉ khi post-check thấy service lên. Exit code 0 mà post-check fail thì Verification Failed. Retry tạo job mới và chạy lại pre-check. Mỗi lần up hoặc down thì ghi một dòng có giờ.")
    add(document, "Phần em tự làm: Em giữ job restart_container lỗi lúc 21:20 ngày 23/10, không xóa. Em tắt và bật SSH trên APP01, tắt và bật WinRM trên WIN01, bấm chạy job 20 khi SSH đã lên, và chụp các ảnh trong báo cáo. Em chịu trách nhiệm về mã nguồn, kết quả test trên lab và nội dung báo cáo này.")

    for path in OUTS:
        path.parent.mkdir(parents=True, exist_ok=True)
        document.save(path)
        print(path)


if __name__ == "__main__":
    main()
