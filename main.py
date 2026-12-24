"""职业学习路径规划后端

输入一个职业（园艺、会计、前端开发、智能驾驶……），返回：
  1. 这个职业能做什么岗位
  2. 需要依次学哪些知识模块（自动按前置关系排序）
  3. 每个模块预计学时、要学什么
  4. 视频课程链接 + 教材书名（没配链接的自动生成搜索链接）

想加新职业，只改 occupations.json，不用动代码。
"""

import json
import re
from collections import deque
from math import ceil
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, Field

# ---------- 1. 读取职业知识库 ----------
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "occupations.json"

with open(DATA_FILE, "r", encoding="utf-8") as f:
    OCCUPATIONS = json.load(f)["occupations"]

# 建索引：职业名 -> 职业数据；别名 -> 职业名
OCC_MAP = {o["name"]: o for o in OCCUPATIONS}
ALIAS_MAP = {}
for occ in OCCUPATIONS:
    for alias in occ.get("aliases", []):
        ALIAS_MAP[alias] = occ["name"]

# 校验前置技能名有没有写错，写错只提醒，不影响运行
for occ in OCCUPATIONS:
    names = {s["name"] for s in occ["skills"]}
    for s in occ["skills"]:
        for pre in s.get("pre", []):
            if pre not in names:
                print(f"[警告] 职业「{occ['name']}」的技能「{s['name']}」前置「{pre}」不存在，已忽略")

app = FastAPI(title="职业学习路径规划接口")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- 2. 请求体 ----------
class PlanRequest(BaseModel):
    major: str = Field(description="想从事的职业/专业，例如：园艺、会计、前端开发、人工智能")
    known_skills: list[str] = Field(default_factory=list, description="已经学过的技能名，没有就留空数组")
    weekly_hours: int = Field(default=10, gt=0, description="每周能投入的学习小时数")


# ---------- 3. 工具函数 ----------
def resolve_occupation(text: str):
    """把用户输入匹配到知识库里的职业名，匹配不到返回 None"""
    text = (text or "").strip()
    if not text:
        return None
    if text in OCC_MAP:                       # 1. 职业全名
        return text
    if text in ALIAS_MAP:                     # 2. 别名
        return ALIAS_MAP[text]
    for name, occ in OCC_MAP.items():         # 3. 模糊：互相包含
        if text in name or name in text:
            return name
        for alias in occ.get("aliases", []):
            if alias in text or text in alias:
                return name
    return None


def search_courses(skill_name: str):
    """没配课程链接的技能，自动生成两个真实可点的搜索页"""
    kw = quote(skill_name)
    return [
        {"title": f"B站搜课：{skill_name}", "url": f"https://search.bilibili.com/all?keyword={kw}"},
        {"title": f"中国大学MOOC 搜课：{skill_name}", "url": f"https://www.icourse163.org/search.htm?search={kw}"},
    ]


def build_books(books, skill_name=""):
    """教材给书名 + 豆瓣搜书链接；没配教材的模块，自动生成搜书链接兜底"""
    if not books:
        kw = quote(f"{skill_name} 教材")
        return [{
            "title": f"豆瓣搜书：{skill_name} 教材",
            "url": f"https://search.douban.com/book/subject_search?search_text={kw}",
        }]
    result = []
    for b in books:
        m = re.search(r"《(.+?)》", b)
        kw = m.group(1) if m else b          # 只拿书名去搜，搜得更准
        result.append({
            "title": b,
            "url": f"https://search.douban.com/book/subject_search?search_text={quote(kw)}",
        })
    return result


def topo_sort(skills):
    """按 pre 前置关系做拓扑排序，没学完前置不会排到前面"""
    by_name = {s["name"]: s for s in skills}
    in_degree = {s["name"]: 0 for s in skills}
    adj = {s["name"]: [] for s in skills}

    for s in skills:
        for pre in s.get("pre", []):
            if pre in by_name and pre != s["name"]:
                adj[pre].append(s["name"])
                in_degree[s["name"]] += 1

    queue = deque(sorted(n for n, d in in_degree.items() if d == 0))
    order = []
    while queue:
        cur = queue.popleft()
        order.append(cur)
        for nxt in adj[cur]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if len(order) != len(skills):
        # 万一数据里出现循环依赖，剩下的按原顺序补上，接口不崩
        order += [s["name"] for s in skills if s["name"] not in order]
    return [by_name[n] for n in order]


def split_stages(sorted_skills, weekly_hours):
    """按每周可用时长切阶段，并算出每个阶段在第几周"""
    raw, cur, cur_hour = [], [], 0
    for s in sorted_skills:
        if cur and cur_hour + s["hour"] > weekly_hours:
            raw.append((cur, cur_hour))
            cur, cur_hour = [], 0
        cur.append(s)
        cur_hour += s["hour"]
    if cur:
        raw.append((cur, cur_hour))

    stages, passed_week = [], 0
    for idx, (skills, stage_hour) in enumerate(raw, start=1):
        stage_week = max(1, ceil(stage_hour / weekly_hours))
        start_week = passed_week + 1
        end_week = passed_week + stage_week
        stages.append({
            "stage": idx,
            "week_range": f"第{start_week}周" if start_week == end_week else f"第{start_week}-{end_week}周",
            "stage_hour": stage_hour,
            "stage_week": stage_week,
            "skills": [
                {
                    "name": s["name"],
                    "hour": s["hour"],
                    "desc": s.get("desc", ""),
                    "courses": s.get("courses") or search_courses(s["name"]),
                    "books": build_books(s.get("books"), s["name"]),
                }
                for s in skills
            ],
        })
        passed_week = end_week
    return stages


# ---------- 4. 接口 ----------
@app.get("/")
def home():
    """打开根地址直接进可视化页面，不用看 JSON"""
    return RedirectResponse(url="/ui")


@app.get("/ui")
def ui():
    """可视化查询页面：输入职业 -> 直接出规划"""
    return FileResponse(BASE_DIR / "ui.html", media_type="text/html; charset=utf-8")


@app.get("/careers")
def careers():
    """给页面用的职业清单（含分类和总学时）"""
    return [
        {
            "career": o["name"],
            "category": o.get("category", "其他"),
            "total_hour": sum(s["hour"] for s in o["skills"]),
        }
        for o in OCCUPATIONS
    ]


@app.get("/occupations")
def list_occupations():
    """列出所有已收录职业，前端可以拿来做下拉框"""
    data = []
    for occ in OCCUPATIONS:
        data.append({
            "career": occ["name"],
            "category": occ.get("category", "其他"),
            "intro": occ["intro"],
            "jobs": occ.get("jobs", []),
            "skill_count": len(occ["skills"]),
            "total_hour": sum(s["hour"] for s in occ["skills"]),
            "skills": [s["name"] for s in topo_sort(occ["skills"])],
        })
    return data


@app.post("/generate-plan")
def generate_plan(req: PlanRequest):
    career = resolve_occupation(req.major)
    if career is None:
        raise HTTPException(
            status_code=404,
            detail=f"知识库里还没有「{req.major}」。目前收录：{'、'.join(OCC_MAP)}（加新职业只要在 occupations.json 里加一段）",
        )

    occ = OCC_MAP[career]
    known = {k.strip() for k in req.known_skills if k and k.strip()}
    todo = [s for s in occ["skills"] if s["name"] not in known]

    if not todo:
        return {
            "career": career,
            "target_type": "occupation",
            "intro": occ["intro"],
            "jobs": occ.get("jobs", []),
            "known_skills": sorted(known),
            "total_hour": 0,
            "total_week": 0,
            "tip": "这个职业的知识模块你都会了，接下来去做作品集或找实习吧。",
            "stages": [],
        }

    sorted_skills = topo_sort(todo)
    stages = split_stages(sorted_skills, req.weekly_hours)
    total_hour = sum(s["hour"] for s in sorted_skills)

    return {
        "career": career,
        "target_type": "occupation",
        "intro": occ["intro"],
        "jobs": occ.get("jobs", []),
        "weekly_hours": req.weekly_hours,
        "known_skills": sorted(known),
        "total_hour": total_hour,
        "total_week": sum(st["stage_week"] for st in stages),
        "tip": "严格按阶段顺序学，前一个模块没学懂别急着往下跳。",
        "stages": stages,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
