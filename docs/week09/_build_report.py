"""Build the week 9 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w9_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week09")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-09-application.md"
OUTS = [
    ROOT / "week-09-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week09\week-09-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-09-application.docx"),
]

RENAMES = {
    "005d2c826071e02fb96027.jpg": "approval8-pending.jpg",
    "0068a7b7eb446b1a325512.jpg": "approval2-operator-pending.jpg",
    "01b2216a6d99edc7b48817.jpg": "job86-approved-execution-failed.jpg",
    "0b4f2c906063e03db97231.jpg": "job92-verified.jpg",
    "0c6d95b4d9475919005623.jpg": "mail-resolved-app01.jpg",
    "0fa5ac7ae08960d7399828.jpg": "approval8-admin-buttons.jpg",
    "16f0382f74dcf482adcd10.jpg": "app01-retry-limit-drawer.jpg",
    "247cbfa5f35673082a4721.jpg": "job88-approved-success.jpg",
    "39bd6c652096a0c8f98722.jpg": "admin-dashboard-healthy.jpg",
    "4361dfb8934b13154a5a16.jpg": "approval3-admin-buttons.jpg",
    "43e86c3020c3a09df9d224.jpg": "approval6-rejected.jpg",
    "486d69b52546a518fc5733.jpg": "approval9-rejected.jpg",
    "4b9aea45a6b626e87fa737.jpg": "mail-approval-requested-10.jpg",
    "525ecd878174012a586514.jpg": "approval3-operator-pending.jpg",
    "536f7db73144b11ae85542.jpg": "approval11-expired-audit.jpg",
    "592635f8790bf955a01a7.jpg": "job43-verification-failed.jpg",
    "5edbed02a1f121af78e09.jpg": "app01-playbook-failed-drawer.jpg",
    "5f5e7d813172b12ce8633.jpg": "job79-low-auto-success.jpg",
    "62f00d2e41ddc18398cc29.jpg": "mail-approval-requested-8.jpg",
    "704c12925e61de3f877039.jpg": "approval11-pending-buttons.jpg",
    "78431f9d536ed3308a7f4.jpg": "app01-nov18-down.jpg",
    "7cd35f0b13f893a6cae940.jpg": "admin-approval-queue.jpg",
    "8295a94de5be65e03caf8.jpg": "job84-running.jpg",
    "8c1a3ac37630f66eaf2119.jpg": "mail-approval-requested-5.jpg",
    "a56388bcc44f44111d5e41.jpg": "approval11-expired.jpg",
    "a9351dec511fd141880e32.jpg": "mail-reboot-success.jpg",
    "ab2891f0dd035d5d041211.jpg": "app01-operator-retry-limit.jpg",
    "b36097bfdb4c5b12025d13.jpg": "approval2-operator-cannot-approve.jpg",
    "b90730de7c2dfc73a53c20.jpg": "approval5-admin-buttons.jpg",
    "bae79f38d3cb53950ada15.jpg": "approval3-admin-header.jpg",
    "bcdb9d04d1f751a908e61.jpg": "web01-incident51-resolved.jpg",
    "bf05badcf62f76712f3e35.jpg": "mail-approval-rejected-9.jpg",
    "c562a5bce94f6911305e25.jpg": "approval6-audit.jpg",
    "c6f103284fdbcf8596ca2.jpg": "jobs-low-form.jpg",
    "ce95e84aa4b924e77da830.jpg": "job92-approved-success.jpg",
    "d9b1e36eaf9d2fc3768c6.jpg": "job43-header.jpg",
    "dee5fe3ab2c932976bd834.jpg": "approval9-audit.jpg",
    "ea43cc9b8068003659795.jpg": "app01-nov18-incident48.jpg",
    "ea52c98d857e05205c6f38.jpg": "approval11-pending.jpg",
    "eb4f75963965b93be07436.jpg": "approval10-operator-cannot-approve.jpg",
    "ee04d5dc992f1971403e26.jpg": "approval6-operator-rejected.jpg",
    "f54a70933c60bc3ee57118.jpg": "operator-approval-queue.jpg",
}

NOTES = {name: name for name in RENAMES.values()}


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
        "# Ảnh test case tuần 9",
        "",
        "Ảnh do em chụp trên portal và Outlook tối 18/11 và tối 20/11. Giờ portal đã cộng bảy tiếng. Bộ zip có 42 khung. Báo cáo Word nhúng các khung chính. Thư mục này giữ đủ các khung. Không có drawer job 71, job 72 và không có trang 403.",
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
