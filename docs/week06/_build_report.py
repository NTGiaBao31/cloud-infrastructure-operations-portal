"""Build the week 6 Word report and copy the renamed lab screenshots."""

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

RAW = Path(r"E:\KLTN\docs\_w6_shots_raw")
ROOT = Path(r"E:\KLTN\docs\week06")
TEMPLATE = Path(r"E:\KLTN\docs\week05\week-05-application.docx")
SHOTS = ROOT / "screenshots"
MD = ROOT / "week-06-application.md"
OUTS = [
    ROOT / "week-06-application.docx",
    Path(r"E:\kltn-nhom\application\docs\week06\week-06-application.docx"),
    Path(r"c:\Users\Gia Bao\Downloads\week-06-application.docx"),
]

RENAMES = {
    "3f96a5d2381db843e10c3.jpg": "web01-incident1-success.jpg",
    "f09c4ed8d31753490a062.jpg": "web01-incident1-success-while-down.jpg",
    "d1dc479fda505a0e03414.jpg": "web01-cooldown-job32.jpg",
    "e28699c5040a8454dd1b6.jpg": "web01-job34-playbook-failed.jpg",
    "9e7a943e09f189afd0e05.jpg": "web01-retry-limit-2030.jpg",
    "e0fc75bfe870682e31617.jpg": "web01-incident2-resolved.jpg",
    "b943090794c814964dd98.jpg": "web01-ssh-blocked.jpg",
    "47e2d3a14e6ece30977f9.jpg": "web01-incident3-resolved-ssh-down.jpg",
    "5d425406c9c9499710d810.jpg": "web01-ssh-up-can-run.jpg",
    "30d8879c1a539a0dc34211.jpg": "web01-job36-running.jpg",
    "4517da53479cc7c29e8d12.jpg": "web01-incident4-retry-limit.jpg",
    "40f341b0dc7f5c21056e13.jpg": "web01-incident4-resolved.jpg",
    "6a0fe74c7a83fadda3921.jpg": "web01-nginx-down-2000.jpg",
    "6947e3047ecbfe95a7da44.jpg": "web01-verification-failed-2140.jpg",
    "f5703033adfc2da274ed15.jpg": "app01-incident5-success.jpg",
    "fd617222efed6fb336fc16.jpg": "app01-cooldown-job38.jpg",
    "59685c2bc1e441ba18f517.jpg": "app01-incident7-success.jpg",
    "1c049547088888d6d19918.jpg": "app01-cooldown-job39.jpg",
    "020cbd482087a0d9f99619.jpg": "app01-retry-limit-2055.jpg",
    "7c36c1725cbddce385ac20.jpg": "app01-incident8-resolved.jpg",
    "de1ddd5e4091c0cf998021.jpg": "app01-ssh-down-app-up.jpg",
    "efd65992c45d44031d4c22.jpg": "app01-blocked-audit.jpg",
    "c56f612bfce47cba25f523.jpg": "app01-ssh-down-and-app-down.jpg",
    "ba55b41129dea980f0cf24.jpg": "app01-service-up-skip.jpg",
    "f0b545f1d83e5860012f25.jpg": "app01-incident9-resolved.jpg",
    "87851fc1820e02505b1f26.jpg": "app01-job42-running.jpg",
    "fa28f26c6fa3effdb6b227.jpg": "app01-execution-failed-job-result.jpg",
    "3ee8bdab2064a03af97528.jpg": "app01-execution-failed-detail.jpg",
    "6fb56ff1f23e72602b2f29.jpg": "app01-verification-failed.jpg",
    "3c583a1ba7d4278a7ec530.jpg": "app01-incident10-resolved.jpg",
    "187b183885f705a95ce614.jpg": "app01-down-2039.jpg",
    "3c92f7d36a1cea42b30d31.jpg": "win01-success-while-down.jpg",
    "31f209b1947e14204d6f32.jpg": "win01-incident11-success.jpg",
    "e0939ad0071f8741de0e33.jpg": "win01-playbook-failed.jpg",
    "d1731b3286fd06a35fec34.jpg": "win01-retry-limit.jpg",
    "ea606423f9ec79b220fd35.jpg": "win01-down-after-incident12.jpg",
    "1846dc0541cac19498db36.jpg": "win01-incident12-resolved.jpg",
    "c337cf7352bcd2e28bad37.jpg": "win01-winrm-down-exporter-up.jpg",
    "5156c6155bdadb8482cb38.jpg": "win01-unreachable-blocked.jpg",
    "71427006edc96d9734d839.jpg": "win01-incident13-resolved.jpg",
    "82e4b8a72568a536fc7940.jpg": "win01-job47-running.jpg",
    "c745c40159ced99080df41.jpg": "win01-verification-job-result.jpg",
    "a28f99cc0403845ddd1242.jpg": "win01-verification-failed.jpg",
    "af8e04ca9905195b401443.jpg": "win01-verification-manual.jpg",
}

NOTES = {
    "web01-incident1-success.jpg": "WEB01 Healthy. Incident 1 success. Nginx :80 up 687 ms. Job 32.",
    "web01-incident1-success-while-down.jpg": "WEB01 drawer vẫn đề Nginx down. Bên dưới là incident 1 success.",
    "web01-cooldown-job32.jpg": "Cooldown. Job 32 lúc 20:27, lần auto sau từ 20:29.",
    "web01-job34-playbook-failed.jpg": "Job 34 exit code 2, MANUAL_REQUIRED, play Recover Nginx.",
    "web01-retry-limit-2030.jpg": "Incident 2, retry limit, playbook failed before verification.",
    "web01-incident2-resolved.jpg": "Incident 2 đóng vì service restored. Nginx up, còn dòng retry limit.",
    "web01-ssh-blocked.jpg": "SSH down. BLOCKED, playbook was not started. Incident 3.",
    "web01-incident3-resolved-ssh-down.jpg": "Nginx up lại trong khi SSH vẫn down. Incident 3 đóng.",
    "web01-ssh-up-can-run.jpg": "SSH up. Restart Nginx can run.",
    "web01-job36-running.jpg": "Job 36 RUNNING, incident 4, attempt mới sau incident 2.",
    "web01-incident4-retry-limit.jpg": "Incident 4 tới retry limit. Attempt bắt đầu lại từ 1.",
    "web01-incident4-resolved.jpg": "Incident 4 đóng. Nginx up.",
    "web01-nginx-down-2000.jpg": "20:00 Nginx down. Dòng retry limit cũ và SSH vẫn up.",
    "web01-verification-failed-2140.jpg": "21:40 post-check cổng 80 fail. Job 48, không có attempt 2.",
    "app01-incident5-success.jpg": "Incident 5 success. App :8080 up 532 ms. Job 37.",
    "app01-cooldown-job38.jpg": "Cooldown job 38. Next auto run 20:52. Alert gắn job 38 và job 37.",
    "app01-incident7-success.jpg": "Incident 7 success. App :8080 up 546 ms. Job 39.",
    "app01-cooldown-job39.jpg": "Cooldown job 39. Alert gắn job 39, job 38, job 37 SUCCESS.",
    "app01-retry-limit-2055.jpg": "Incident 8. Job 40 rồi job 41, retry limit.",
    "app01-incident8-resolved.jpg": "Incident 8 đóng. App :8080 up. Dòng retry limit còn trong log.",
    "app01-ssh-down-app-up.jpg": "App up, SSH down. Remediation unavailable. Incident 8 đã đóng.",
    "app01-blocked-audit.jpg": "BLOCKED, management channel unavailable, playbook was not started.",
    "app01-ssh-down-and-app-down.jpg": "App down và SSH down. Incident 9 BLOCKED.",
    "app01-service-up-skip.jpg": "Skipped vì service is up. SSH up, Restart container can run.",
    "app01-incident9-resolved.jpg": "Incident 9 đóng. App up, SSH up.",
    "app01-job42-running.jpg": "Job 42 RUNNING, restart_container, incident 10.",
    "app01-execution-failed-job-result.jpg": "job.result Playbook failed before verification.",
    "app01-execution-failed-detail.jpg": "Retry limit và execution failed trên cùng drawer.",
    "app01-verification-failed.jpg": "21:11 verification failed. Manual required. Không retry tiếp theo kiểu post-check.",
    "app01-incident10-resolved.jpg": "Incident 10 đóng vì service restored. Retry_count lần sau về 0.",
    "app01-down-2039.jpg": "20:39 App down. Drawer còn dòng audit của lần lỗi trước.",
    "win01-success-while-down.jpg": "Drawer còn đề exporter down. Bên dưới incident 11 success, 953 ms.",
    "win01-incident11-success.jpg": "WIN01 Healthy. Incident 11 success. Job 44.",
    "win01-playbook-failed.jpg": "job.result Playbook failed before verification. Incident 12.",
    "win01-retry-limit.jpg": "Job 45 rồi job 46. MANUAL_REQUIRED, retry limit.",
    "win01-down-after-incident12.jpg": "Incident 12 đã đóng, probe mới ghi exporter down.",
    "win01-incident12-resolved.jpg": "Exporter up. Incident 12 đóng, retry_count lần sau về 0.",
    "win01-winrm-down-exporter-up.jpg": "WinRM down, exporter up. Host Degraded. Playbook không chạy.",
    "win01-unreachable-blocked.jpg": "Cả exporter và WinRM down. Unreachable, BLOCKED. Incident 13.",
    "win01-incident13-resolved.jpg": "Incident 13 đóng. WinRM up, exporter up, action can run.",
    "win01-job47-running.jpg": "Job 47 RUNNING, restart_windows_exporter.",
    "win01-verification-job-result.jpg": "Wait for Windows Exporter port 9182 failed. Job 47.",
    "win01-verification-failed.jpg": "VERIFICATION_FAILED, no retry. Incident 14.",
    "win01-verification-manual.jpg": "Manual intervention required sau post-check cổng 9182.",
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
        "# Ảnh test case tuần 6",
        "",
        "Ảnh do em chụp trên portal lab tối 4/11, drawer của WEB01, APP01 và WIN01. Giờ trong ảnh là giờ đã cộng bảy tiếng. Bộ zip có 44 khung. Nhiều khung là cùng một drawer kéo lên hoặc xuống. Báo cáo Word nhúng mỗi loại một ảnh. Thư mục này giữ đủ các khung.",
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
        print(path)


if __name__ == "__main__":
    main()
