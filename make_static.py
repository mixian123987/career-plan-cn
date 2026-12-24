"""把 occupations.json 打包成一个单文件网页（离线可用、可直接上传托管）

用法：python make_static.py
输出：dist/index.html
"""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "occupations.json"
MAJORS = BASE / "majors.json"
TPL = BASE / "static_template.html"
OUT_DIR = BASE / "dist"
OUT = OUT_DIR / "index.html"
DOCS = BASE / "docs" / "index.html"   # GitHub Pages 用这个目录


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    occ = data["occupations"]
    majors = []
    if MAJORS.exists():
        majors = json.loads(MAJORS.read_text(encoding="utf-8")).get("majors", [])
    tpl = TPL.read_text(encoding="utf-8")

    payload = json.dumps({"occupations": occ, "majors": majors},
                         ensure_ascii=False, separators=(",", ":"))
    html = tpl.replace("__DATA__", payload)

    OUT_DIR.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")

    DOCS.parent.mkdir(exist_ok=True)
    DOCS.write_text(html, encoding="utf-8")

    modules = sum(len(o["skills"]) for o in occ)
    courses = sum(len(t["courses"]) for m in majors for t in m.get("terms", []))
    print(f"已生成：{OUT}")
    print(f"职业/学科 {len(occ)} 个，模块 {modules} 个；"
          f"专业 {len(majors)} 个，课程 {courses} 门；"
          f"文件大小 {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
