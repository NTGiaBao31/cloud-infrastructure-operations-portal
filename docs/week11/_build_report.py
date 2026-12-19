"""Build the week 11 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w11_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week11")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-11-application.md"
OUTS = [
    ROOT / "week-11-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week11\week-11-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-11-application.docx"),
]

RENAMES = {
    "b19fb97f30e1b0bfe9f07.jpg": "inc101-open-high.jpg",
    "91d05d39d4a754f90db69.jpg": "approval13-pending.jpg",
    "b7389adb1345931bca5410.jpg": "approval13-approved-detail.jpg",
    "2b7ba49c2d02ad5cf41311.jpg": "approval13-audit.jpg",
    "863d4dd4c44a44141d5b12.jpg": "approval-queue-history.jpg",
    "2267eb8e6210e24ebb018.jpg": "jobs-high-form.jpg",
    "1f2f82ce0b508b0ed24114.jpg": "job127-header.jpg",
    "9bcb5322dabc5ae203ad15.jpg": "job127-verified.jpg",
    "9c1a9bfa1264923acb7513.jpg": "inc104-resolved.jpg",
    "067eb6993f07bf59e6163.jpg": "job118-http200.jpg",
    "0350cbb3422dc2739b3c2.jpg": "job118-header.jpg",
    "98725291db0f5b51021e1.jpg": "inc97-resolved.jpg",
    "cba0cd4044dec4809dcf5.jpg": "job120-header.jpg",
    "028d8c6a05f485aadce56.jpg": "job120-http200.jpg",
    "6a50e7b76e29ee77b7384.jpg": "inc98-resolved.jpg",
}

NOTES = {
    "inc101-open-high.jpg": "INC-101 OPEN, request 13 HIGH, playbook chưa chạy.",
    "approval13-pending.jpg": "Request 13 pending. Request 11 vẫn APPROVAL_EXPIRED.",
    "approval13-approved-detail.jpg": "Request 13 approved, ảnh còn execution NOT_RUN.",
    "approval13-audit.jpg": "Audit approval.requested và approval.approved của request 13.",
    "approval-queue-history.jpg": "Request 13 job 123. Request 11 vẫn hết hạn.",
    "jobs-high-form.jpg": "Form Reboot server, risk HIGH, nút Request Approval.",
    "job127-header.jpg": "Job 127 HIGH APPROVED, incident 104.",
    "job127-verified.jpg": "Job 127 PASSED. Nginx 187 ms, Node Exporter từ MON01.",
    "inc104-resolved.jpg": "INC-104 RESOLVED, request 17, job 127.",
    "job118-http200.jpg": "Job 118 Nginx HTTP 200, 297 ms.",
    "job118-header.jpg": "Job 118 LOW AUTO SUCCESS, incident 97.",
    "inc97-resolved.jpg": "INC-097 RESOLVED, job 118.",
    "job120-header.jpg": "Job 120 WIN01 AUTO SUCCESS, incident 98.",
    "job120-http200.jpg": "Job 120 Metrics HTTP 200, 468 ms.",
    "inc98-resolved.jpg": "INC-098 RESOLVED, job 120.",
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
        "# Ảnh test case tuần 11",
        "",
        "Ảnh do em chụp trên portal tối 04/12. Giờ portal đã cộng bảy tiếng. Bộ zip có 15 khung. Không có ảnh manual MANAGEMENT_BLOCKED, không có trang 403, không có drawer job 71, job 72 và không có badge CLOSED.",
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
