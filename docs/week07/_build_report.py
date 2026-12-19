"""Build the week 7 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w7_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week07")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-07-application.md"
OUTS = [
    ROOT / "week-07-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week07\week-07-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-07-application.docx"),
]

RENAMES = {
    "2aoborayoch9fo5wamwv6ihhqiygelzn5h0oidzw1.jpg": "azure01-inventory-dashboard.jpg",
    "2aoborayopm5zvhwaxal5a9qgy6z0t9nhi33kqki2.jpg": "users-entra-roles.jpg",
    "ab5d5b6398b618e841a73.jpg": "azure01-nginx-down-2241.jpg",
    "2aoborayd6uianzqxbroqhqez275baaymljkamni6.jpg": "azure01-success-incident22.jpg",
    "2aoborayczgkehswyeflksifr5bagisoq31tj1h65.jpg": "azure01-success-verified.jpg",
    "2aoboraybsqllrw6i3ksw7hodmlcfn50pun0yhmq4.jpg": "azure01-cooldown-job53.jpg",
    "2aoboraye229hhhg5gdmqlyvcxvlifkaggth6ecc8.jpg": "azure01-cooldown-job54.jpg",
    "2aoboraydtmccxiwojck0m2ybgs4hsdq1cuks3wk7.jpg": "azure01-alert-jobs.jpg",
    "2aoborayej19aptaytwlcs2w74vxnpvrjs10svhs9.jpg": "azure01-job55-running.jpg",
    "2aoborayet0fh3mmjvygpo8j1w4mthigblcbgywa10.jpg": "azure01-execution-started.jpg",
    "2aoborayeaictvdtonjd81cqwq5mfv6p3fdotckq11.jpg": "azure01-retry-limit.jpg",
    "2aoborayegtnjdhd6fgr3mar1k1k5cr6ogrqs57a12.jpg": "azure01-execution-failed-detail.jpg",
    "2aoborayfepizkiux13gox1nszxv7kdzbsy3zb1m13.jpg": "azure01-incident23-resolved.jpg",
    "2aoborayfrheuzzyyualdnphnbsq33wyc3cp6cv214.jpg": "azure01-ssh-blocked.jpg",
    "2aoborayfesnavxs5sumalhbtvaffmtqvtujf03k15.jpg": "azure01-blocked-then-restored.jpg",
    "2aoborayfr97syx8ijit7qhoa5wijlgow8yt4mik16.jpg": "azure01-ssh-up-can-run.jpg",
    "300120481460527822817.jpg": "azure01-job57-running.jpg",
    "2aoboraygssexe9ippvtromqpuy8vuf3v1aynjvi18.jpg": "azure01-verification-started.jpg",
    "2aoboraygahisoqbbht0nsmx8o5evdngo5e6b6a419.jpg": "azure01-execution-succeeded-verify-failed.jpg",
    "2aoboraygjx1ibtoxpup2cc2qqs7xzke6v1iegcu20.jpg": "azure01-verification-failed.jpg",
    "2aoborayh1gclm32cmcnuhpifn9j7vp5uyqey6yy21.jpg": "azure01-incident25-resolved.jpg",
    "2aoborameiwwahlzxvfjpajol9dwpamkfmpplq4g27.jpg": "azure01-incident30-resolved.jpg",
    "ef79b1407295f2cbab8426.jpg": "mail-service-down.jpg",
    "2aoboramebii4iwthmwvsyrzn4askj4z3nwlp1hg25.jpg": "mail-remediation-started.jpg",
    "2aoboramebuda5c8iuf0v1qssui4wokqrozvcnia23.jpg": "mail-verification-failed.jpg",
    "2aoborameba9lbgfy5zhr58zmtpuzamvsnkwewyg22.jpg": "mail-manual-required.jpg",
    "2aoboramebqw9okkrgswrdyf6u5zp7xaev7yksya24.jpg": "mail-resolved.jpg",
}

NOTES = {
    "azure01-inventory-dashboard.jpg": "22:37. AZURE01 Cloud, 20.243.24.91, SSH UP.",
    "users-entra-roles.jpg": "Users. Role đọc từ Entra App Role, portal không gán.",
    "azure01-nginx-down-2241.jpg": "22:41 Nginx down, SSH UP, gợi ý Restart Nginx.",
    "azure01-success-incident22.jpg": "23:00 incident 22 resolved success. Job 54.",
    "azure01-success-verified.jpg": "Nginx :80 up 202 ms.",
    "azure01-cooldown-job53.jpg": "Cooldown job 53, next auto run 22:59.",
    "azure01-cooldown-job54.jpg": "Cooldown job 54, next auto run 23:02.",
    "azure01-alert-jobs.jpg": "Alert gắn job 54, job 53 và job 50.",
    "azure01-job55-running.jpg": "23:02 job 55 RUNNING.",
    "azure01-execution-started.jpg": "Auto-remediation started, Result RUNNING.",
    "azure01-retry-limit.jpg": "Job 55 rồi job 56, retry limit.",
    "azure01-execution-failed-detail.jpg": "Playbook failed before verification.",
    "azure01-incident23-resolved.jpg": "23:04 incident 23 đóng, Nginx up.",
    "azure01-ssh-blocked.jpg": "SSH down. BLOCKED, playbook was not started. Incident 24.",
    "azure01-blocked-then-restored.jpg": "Incident 24 resolved. Dòng blocked còn trong log.",
    "azure01-ssh-up-can-run.jpg": "SSH up. Restart Nginx can run.",
    "azure01-job57-running.jpg": "23:05 job 57 RUNNING.",
    "azure01-verification-started.jpg": "Auto started, Result RUNNING. Incident 25.",
    "azure01-execution-succeeded-verify-failed.jpg": "Execution xong, verification failed, không retry.",
    "azure01-verification-failed.jpg": "23:06 post-check cổng 80 failed. Job 57.",
    "azure01-incident25-resolved.jpg": "23:07 incident 25 đóng.",
    "azure01-incident30-resolved.jpg": "21:56 ngày 6/11. Incident 30 resolved. Job 59.",
    "mail-service-down.jpg": "Mail Service Down tới KLTN-Alert-Critical.",
    "mail-remediation-started.jpg": "Mail Remediation Started tới nhóm Warning.",
    "mail-verification-failed.jpg": "Mail Verification Failed tới nhóm Critical.",
    "mail-manual-required.jpg": "Mail Manual Required tới nhóm Critical.",
    "mail-resolved.jpg": "Mail Resolved tới KLTN-Alert-Info.",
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
        "# Ảnh test case tuần 7",
        "",
        "Ảnh do em chụp trên portal và Outlook tối 5/11 và tối 6/11. Giờ portal đã cộng bảy tiếng. Bộ zip có 27 khung. Báo cáo Word nhúng đủ các khung.",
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
