"""Build the week 10 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w10_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week10")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-10-application.md"
OUTS = [
    ROOT / "week-10-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week10\week-10-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-10-application.docx"),
]

RENAMES = {
    "e63af8187f97ffc9a68648.jpg": "inc90-open-blocked.jpg",
    "03edc6cc4143c11d985230.jpg": "inc88-open-approval.jpg",
    "568590a4172b9775ce3a42.jpg": "inc87-acknowledged.jpg",
    "4f737b52fcdd7c8325cc41.jpg": "incidents-list-states.jpg",
    "035e277fa0f020ae79e113.jpg": "inc76-in-progress.jpg",
    "548e61afe620667e3f3125.jpg": "inc77-in-progress.jpg",
    "9b16b9373eb8bee6e7a99.jpg": "inc74-resolved.jpg",
    "4a036523e2ac62f23bbd11.jpg": "inc75-resolved.jpg",
    "0c12c13046bfc6e19fae37.jpg": "inc89-resolved.jpg",
    "91b4f6967119f147a80840.jpg": "job115-http200.jpg",
    "661eae3f29b0a9eef0a11.jpg": "web01-http200-new-incident.jpg",
    "e6badf9b5814d84a810510.jpg": "win01-http200.jpg",
    "cbd802f9857605285c6734.jpg": "inc88-resolved.jpg",
    "a5cb9dea1a659a3bc37432.jpg": "job114-approved-success.jpg",
    "63e253c3d44c54120d5d31.jpg": "approval-queue-request11-expired.jpg",
    "6403012186ae06f05fbf46.jpg": "approval-queue-history.jpg",
    "ad3e531fd49054ce0d8126.jpg": "runbook-restart-container.jpg",
    "cfb31091971e17404e0f27.jpg": "job104-task-failed.jpg",
    "7218463ac1b541eb18a447.jpg": "viewer-no-manual.jpg",
    "6ab67794f01b7045290a12.jpg": "azure01-old-job71-link.jpg",
}

NOTES = {
    "inc90-open-blocked.jpg": "INC-090 OPEN, SSH hoặc WinRM down, không có job.",
    "inc88-open-approval.jpg": "INC-088 OPEN, request 12, playbook chưa chạy.",
    "inc87-acknowledged.jpg": "INC-087 ACKNOWLEDGED, job 113.",
    "incidents-list-states.jpg": "Danh sách OPEN, ACKNOWLEDGED, RESOLVED.",
    "inc76-in-progress.jpg": "INC-076 IN_PROGRESS, job 100 đang chạy.",
    "inc77-in-progress.jpg": "INC-077 IN_PROGRESS, job 103.",
    "inc74-resolved.jpg": "INC-074 RESOLVED, job 98, nút Close Incident.",
    "inc75-resolved.jpg": "INC-075 RESOLVED, job 99, nút Close Incident.",
    "inc89-resolved.jpg": "INC-089 RESOLVED, job 115, chưa closed.",
    "job115-http200.jpg": "Job 115, Nginx HTTP 200, 610 ms.",
    "web01-http200-new-incident.jpg": "INC-069 resolved, HTTP 200 593 ms, incident sau là mới.",
    "win01-http200.jpg": "WIN01 HTTP 200 cổng 9182, 1078 ms.",
    "inc88-resolved.jpg": "INC-088 RESOLVED sau request 12 và job 114.",
    "job114-approved-success.jpg": "Job 114 MEDIUM APPROVED SUCCESS.",
    "approval-queue-request11-expired.jpg": "Request 12 pending. Request 11 vẫn APPROVAL_EXPIRED.",
    "approval-queue-history.jpg": "Request 12 approved job 114. Request 11 vẫn hết hạn.",
    "runbook-restart-container.jpg": "Runbook restart-app-container, risk LOW, HTTP 200 cổng 8080.",
    "job104-task-failed.jpg": "Job 104 fail ở task Start app01-web, verification skipped.",
    "viewer-no-manual.jpg": "Viewer không có nút manual. Không phải trang 403.",
    "azure01-old-job71-link.jpg": "Link chữ Job 71 trong alert cũ, không phải drawer job 71.",
}


def copy_shots():
    SHOTS.mkdir(parents=True, exist_ok=True)
    if all((SHOTS / name).exists() for name in RENAMES.values()):
        return
    missing = []
    for source, target in RENAMES.items():
        src = RAW / source
        if not src.exists():
            missing.append(source)
            continue
        shutil.copyfile(src, SHOTS / target)
    if missing:
        raise SystemExit("missing screenshots: " + ", ".join(missing))
    lines = [
        "# Ảnh test case tuần 10",
        "",
        "Ảnh do em chụp trên portal chiều và tối 28/11. Giờ portal đã cộng bảy tiếng. Bộ zip có 48 khung. Báo cáo Word nhúng các khung chính. Thư mục này giữ các khung đó. Không có badge CLOSED, không có drawer job 71, job 72 và không có trang 403.",
        "",
        "| File | Nội dung |",
        "| --- | --- |",
    ]
    for name in sorted(NOTES):
        lines.append(f"| `{name}` | {NOTES[name]} |")
    lines.append("")
    (SHOTS / "README.md").write_text("\n".join(lines), encoding="utf-8")


def clear(document):
    body = document.element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)
    for rel in list(document.part.rels.values()):
        if rel.reltype.endswith("/image"):
            document.part.drop_rel(rel.rId)


def add(document, text, style="Normal"):
    paragraph = document.add_paragraph(text, style=style)
    for run in paragraph.runs:
        run.font.size = Pt(12)
    return paragraph


def add_table(document, rows):
    grid = document.add_table(rows=len(rows), cols=len(rows[0]))
    grid.style = "Table Grid"
    for r_index, row in enumerate(rows):
        for c_index, value in enumerate(row):
            grid.rows[r_index].cells[c_index].text = value
    document.add_paragraph("")


def link_text(line):
    out = []
    index = 0
    while index < len(line):
        start = line.find("[", index)
        if start < 0:
            out.append(line[index:])
            break
        mid = line.find("](", start)
        end = line.find(")", mid if mid > 0 else start)
        if mid < 0 or end < 0:
            out.append(line[index:])
            break
        out.append(line[index:start])
        label = line[start + 1 : mid]
        url = line[mid + 2 : end]
        if url.startswith("screenshots/"):
            out.append(label)
        elif label == url or url.startswith("http"):
            out.append(url if label == url else f"{label} {url}")
        else:
            out.append(f"{label} ({url})")
        index = end + 1
    return "".join(out).replace("`", "")


def picture(document, name, caption):
    add(document, caption)
    path = SHOTS / name
    document.add_picture(str(path), width=Inches(6.3))
    document.add_paragraph("")


def render(document, text):
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if line.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
                if not all(set(cell) <= set("-: ") for cell in cells):
                    rows.append([link_text(cell) for cell in cells])
                index += 1
            if rows:
                add_table(document, rows)
            continue
        if line.startswith("!["):
            end = line.find("](")
            caption = line[2:end]
            name = line[end + 2 :].rstrip(")").split("/")[-1]
            picture(document, name, caption)
        elif line.startswith("# "):
            add(document, line[2:], "Title")
        elif line.startswith("## "):
            add(document, line[3:], "Heading 1")
        elif line.startswith("### "):
            add(document, line[4:], "Heading 2")
        elif line.startswith("- "):
            add(document, link_text(line[2:]), "List Bullet")
        elif line.strip():
            add(document, link_text(line))
        index += 1


def main():
    copy_shots()
    document = Document(str(TEMPLATE))
    clear(document)
    render(document, MD.read_text(encoding="utf-8"))
    for path in OUTS:
        path.parent.mkdir(parents=True, exist_ok=True)
        document.save(path)
        print(path, path.stat().st_size)


if __name__ == "__main__":
    main()
