"""Build the week 12 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w12_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week12")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-12-application.md"
OUTS = [
    ROOT / "week-12-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week12\week-12-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-12-application.docx"),
]

RENAMES = {
    "1f136a4c7af5faaba3e414.jpg": "approval-queue.jpg",
    "231e504140f8c0a699e912.jpg": "incidents-list.jpg",
    "2728537743cec3909adf18.jpg": "dashboard-healthy.jpg",
    "28600b3c1b859bdbc29411.jpg": "azure01-ssh-up.jpg",
    "2e8f96d3866a06345f7b17.jpg": "audit-checks.jpg",
    "30634c3c5c85dcdb85941.jpg": "web01-service-up.jpg",
    "3e73432c5395d3cb8a848.jpg": "job139-header.jpg",
    "565c1e030eba8ee4d7ab7.jpg": "inc114-resolved.jpg",
    "71b398ef8856080851476.jpg": "job138-http200.jpg",
    "831b334423fda3a3faec16.jpg": "alerts-resolved.jpg",
    "89563a092ab0aaeef3a19.jpg": "job139-http200.jpg",
    "8f6a5e364e8fced1979e15.jpg": "servers-mon01-down.jpg",
    "b813c94cd9f559ab00e44.jpg": "inc113-resolved.jpg",
    "ba37666b76d2f68cafc313.jpg": "jobs-manual-form.jpg",
    "c762283d3884b8dae1953.jpg": "app01-approval-requested.jpg",
    "ca8226dd3664b63aef752.jpg": "app01-incident-opened.jpg",
    "d96d0132118b91d5c89a5.jpg": "job138-header.jpg",
    "dc516e0d7eb4feeaa7a510.jpg": "azure01-ssh-down.jpg",
}

NOTES = {
    "dashboard-healthy.jpg": "20:16. Năm host Healthy. AZURE01 SSH UP.",
    "azure01-ssh-up.jpg": "20:13. SSH :22 is up. Dòng 20:12 vẫn là down.",
    "azure01-ssh-down.jpg": "20:12. SSH :22 is down. Playbook was not started.",
    "servers-mon01-down.jpg": "20:16:08. MON01 down, sớm hơn dashboard Healthy.",
    "incidents-list.jpg": "INC-111 OPEN. INC-108, 107, 106, 105 đã RESOLVED.",
    "app01-incident-opened.jpg": "Incident 111 opened. Auto không chạy vì MEDIUM.",
    "app01-approval-requested.jpg": "Approval requested. Playbook was not started.",
    "approval-queue.jpg": "Request 20–22 APPROVED. Request 23 và 24 hết hạn.",
    "job138-header.jpg": "Job 138 WEB01 AUTO, incident 113.",
    "job138-http200.jpg": "Nginx HTTP 200, 327 ms.",
    "inc113-resolved.jpg": "INC-113 RESOLVED, job 138.",
    "web01-service-up.jpg": "Service is up, auto không chạy thêm.",
    "job139-header.jpg": "Job 139 APP01 AUTO, incident 114.",
    "job139-http200.jpg": "Application HTTP 200, 187 ms.",
    "inc114-resolved.jpg": "INC-114 RESOLVED, job 139.",
    "alerts-resolved.jpg": "AZURE01 resolved. WIN01 vẫn firing nhưng service is up.",
    "audit-checks.jpg": "check.down và check.up lúc 20:14 và 20:16.",
    "jobs-manual-form.jpg": "Form manual WEB01, risk LOW.",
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
        "# Ảnh test case tuần 12",
        "",
        "Ảnh do em chụp trên portal tối 16/12. Giờ portal đã cộng bảy tiếng. Bộ zip có 18 khung. Không có ảnh SHA-256, không có ảnh mật khẩu vault, không có trang 403, không có drawer job 71, job 72 và không có badge CLOSED.",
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
