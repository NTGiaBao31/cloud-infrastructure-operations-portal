"""Build the week 8 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w8_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week08")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-08-application.md"
OUTS = [
    ROOT / "week-08-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week08\week-08-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-08-application.docx"),
]

RENAMES = {
    "ea681e161df09daec4e12.jpg": "01-admin-manual-remediation-allowed.jpg",
    "cf8564ff6719e747be086.jpg": "02-operator-manual-remediation-allowed.jpg",
    "0728cf54ccb24cec15a34.jpg": "03-viewer-manual-remediation-denied.jpg",
    "9cea4e964d70cd2e94611.jpg": "admin-dashboard.jpg",
    "40a190dd933b13654a2a5.jpg": "operator-dashboard.jpg",
    "c39e6ae46902e95cb0133.jpg": "viewer-dashboard.jpg",
    "5db541ca422cc2729b3d7.jpg": "operator-web01-job66-success.jpg",
    "f2f2238e2068a036f9798.jpg": "operator-web01-job66-verified.jpg",
    "ba06cc7ccf9a4fc4168b9.jpg": "operator-web01-job66-audit.jpg",
    "0b037479779ff7c1ae8e10.jpg": "azure01-duplicate-drawer.jpg",
    "b29c1ce61f009f5ec61111.jpg": "azure01-job67-duplicate.jpg",
    "5141493e4ad8ca8693c912.jpg": "azure01-duplicate-audit.jpg",
    "bf6dc217c1f141af18e013.jpg": "mail-execution-failed.jpg",
    "e171f30ef0e870b629f915.jpg": "azure01-job74-header.jpg",
    "c2e1d19ed27852260b6916.jpg": "azure01-job74-execution-failed.jpg",
    "520c4f734c95cccb958417.jpg": "azure01-job74-playbook-failed.jpg",
    "66457f3a7cdcfc82a5cd14.jpg": "mail-retry.jpg",
    "8929235320b5a0ebf9a419.jpg": "azure01-job78-blocked.jpg",
    "cb1a69606a86ead8b39720.jpg": "azure01-job78-not-run.jpg",
    "ced6b2acb14a3114685b21.jpg": "azure01-job78-audit.jpg",
    "a907b678b59e35c06c8f18.jpg": "mail-blocked.jpg",
}

NOTES = {
    "01-admin-manual-remediation-allowed.jpg": "21:13 job 64. Admin MANUAL WEB01 SUCCESS.",
    "02-operator-manual-remediation-allowed.jpg": "21:23 job 65. Operator MANUAL WEB01 SUCCESS.",
    "03-viewer-manual-remediation-denied.jpg": "21:19 Viewer. Manual remediation is not available for this role.",
    "admin-dashboard.jpg": "21:10 Admin ntgbao@cucbong.id.vn. Menu Users.",
    "operator-dashboard.jpg": "21:22 Operator bui.phuong@cucbong.id.vn.",
    "viewer-dashboard.jpg": "21:18 Viewer. Không có Users và Audit Log.",
    "operator-web01-job66-success.jpg": "21:26 job 66 SUCCESS. Incident 41.",
    "operator-web01-job66-verified.jpg": "Job 66. Nginx :80 up 562 ms.",
    "operator-web01-job66-audit.jpg": "Audit job 66. Actor operator, mode MANUAL, result SUCCESS.",
    "azure01-duplicate-drawer.jpg": "Job 67 drawer DUPLICATE_SKIPPED. Active job 60.",
    "azure01-job67-duplicate.jpg": "Job 67. Execution không chạy.",
    "azure01-duplicate-audit.jpg": "Audit job 67. NOT_RUN, DUPLICATE_SKIPPED.",
    "mail-execution-failed.jpg": "21:41 Mail Execution Failed tới nhóm Critical. Job 69.",
    "azure01-job74-header.jpg": "22:03 job 74 EXECUTION_FAILED. Retry NO.",
    "azure01-job74-execution-failed.jpg": "Job 74. systemctl restart nginx rc 1.",
    "azure01-job74-playbook-failed.jpg": "Audit job 74. Playbook failed before verification.",
    "mail-retry.jpg": "22:04 Mail Retry. AUTO, SYSTEM. Job 75.",
    "azure01-job78-blocked.jpg": "22:07 job 78 MANAGEMENT_BLOCKED.",
    "azure01-job78-not-run.jpg": "Job 78. Stdout trống. Playbook không chạy.",
    "azure01-job78-audit.jpg": "Audit job 78. Operator, MANUAL, NOT_RUN.",
    "mail-blocked.jpg": "22:07 Mail Blocked tới nhóm Warning.",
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
        "# Ảnh test case tuần 8",
        "",
        "Ảnh do em chụp trên portal và Outlook tối 13/11. Giờ portal đã cộng bảy tiếng. Bộ zip có 21 khung. Báo cáo Word nhúng đủ các khung.",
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
