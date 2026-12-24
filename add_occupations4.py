# -*- coding: utf-8 -*-
"""第四批：考古 / 文物修复 / 博物馆策展（自动去重、自动校验前置模块）

用法：python add_occupations4.py
"""

import json
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "occupations.json"

NEW = [
    {"name": "考古学", "category": "文科", "aliases": ["考古", "文博", "田野考古", "考古学专业", "文物考古"],
     "intro": "合法的“挖土”是科学：地层、类型、记录，一铲子下去信息就毁了，所以先学会慢。",
     "jobs": ["考古研究所/文物局", "田野考古技工", "博物馆藏品部", "文保与遗址管理"],
     "skills": [
        {"name": "考古学通论", "hour": 30, "desc": "考古学方法、中国考古学文化序列", "pre": [], "books": ["《考古学通论》"]},
        {"name": "田野调查与发掘", "hour": 35, "desc": "探方布设、发掘流程、遗迹清理与采样", "pre": ["考古学通论"], "books": ["《田野考古工作规程》"]},
        {"name": "地层学与类型学", "hour": 30, "desc": "层位关系、器物分期、年代判断", "pre": ["田野调查与发掘"], "books": ["《考古学：理论、方法与实践》"]},
        {"name": "文物绘图与摄影", "hour": 25, "desc": "器物线图、遗迹平剖面、考古摄影", "pre": ["地层学与类型学"], "books": ["《考古绘图》"]},
        {"name": "报告编写与文保法规", "hour": 25, "desc": "发掘报告体例、文物保护法、遗址管理", "pre": ["文物绘图与摄影"], "books": ["《文物保护法》释义"]},
     ]},
    {"name": "文物修复", "category": "文科", "aliases": ["文物修复师", "古籍修复", "陶瓷修复", "书画修复", "青铜器修复"],
     "intro": "把碎成几十片的器物拼回去：材料要懂、手要稳，修完还得看不出修过。",
     "jobs": ["博物馆修复室", "文保中心", "古籍修复机构", "私人修复工作室"],
     "skills": [
        {"name": "文物材质与病害", "hour": 30, "desc": "陶瓷金属纸质材质、劣化机理与检测", "pre": [], "books": ["《文物保护学基础》"]},
        {"name": "清洁与加固", "hour": 35, "desc": "除锈除垢、脱盐、渗透加固与粘接", "pre": ["文物材质与病害"], "books": ["《文物修复技术》"]},
        {"name": "陶瓷与金属修复", "hour": 30, "desc": "拼对补配、做色、青铜去锈与缓蚀", "pre": ["清洁与加固"], "books": ["《陶瓷器修复》"]},
        {"name": "书画与古籍修复", "hour": 30, "desc": "揭裱托裱、补纸补绢、装裱与函套", "pre": ["清洁与加固"], "books": ["《中国书画装裱与修复》"]},
        {"name": "修复档案与行业规范", "hour": 20, "desc": "修复记录、可逆性原则、伦理与安全", "pre": ["陶瓷与金属修复"], "books": ["《文物修复档案规范》"]},
     ]},
    {"name": "博物馆策展", "category": "文科", "aliases": ["博物馆学", "策展人", "展陈设计", "博物馆讲解", "策展"],
     "intro": "把一堆文物讲成一个故事：内容脚本、空间动线、灯光版式，最后还要让人愿意看第二遍。",
     "jobs": ["博物馆策展部", "展陈设计公司", "美术馆公共教育", "文旅展馆策划"],
     "skills": [
        {"name": "博物馆学基础", "hour": 30, "desc": "博物馆类型、功能、中外博物馆史", "pre": [], "books": ["《博物馆学基础》"]},
        {"name": "藏品管理与登记", "hour": 30, "desc": "入藏登账、编目、库房温湿度与安全", "pre": ["博物馆学基础"], "books": ["《藏品管理学》"]},
        {"name": "展览内容策划", "hour": 30, "desc": "主题提炼、展品组合、大纲与说明文字", "pre": ["藏品管理与登记"], "books": ["《展览策划与设计》"]},
        {"name": "展陈设计与灯光", "hour": 30, "desc": "动线布局、展柜与版式、照明与色彩", "pre": ["展览内容策划"], "books": ["《展陈设计》"]},
        {"name": "讲解与教育活动", "hour": 20, "desc": "讲解词撰写、社教活动、志愿者培训", "pre": ["展陈设计与灯光"], "books": ["《博物馆教育与讲解》"]},
     ]},
]


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    occ = data["occupations"]

    names = {o["name"] for o in occ}
    alias = set()
    for o in occ:
        alias.update(o.get("aliases", []))

    added, skipped, dropped_alias = [], [], []
    for item in NEW:
        if item["name"] in names:
            skipped.append(item["name"])
            continue

        skill_names = {s["name"] for s in item["skills"]}
        for s in item["skills"]:
            for p in s.get("pre", []):
                if p not in skill_names:
                    raise SystemExit(f"[前置写错] {item['name']} / {s['name']} 引用了不存在的模块：{p}")

        kept = []
        for a in item.get("aliases", []):
            if a in names or a in alias:
                dropped_alias.append(f"{item['name']}::{a}")
            else:
                kept.append(a)
        item["aliases"] = kept

        occ.append(item)
        names.add(item["name"])
        alias.update(kept)
        added.append(item["name"])

    shutil.copy(DATA, DATA.with_name("occupations.bak.json"))
    DATA.write_text(json.dumps({"occupations": occ}, ensure_ascii=False), encoding="utf-8")

    modules = sum(len(o["skills"]) for o in occ)
    print(f"新增 {len(added)} 个职业：{'、'.join(added)}")
    if skipped:
        print(f"已存在跳过：{'、'.join(skipped)}")
    if dropped_alias:
        print(f"别名冲突已剔除：{'、'.join(dropped_alias)}")
    print(f"现在共 {len(occ)} 个职业，{modules} 个模块")


if __name__ == "__main__":
    main()
