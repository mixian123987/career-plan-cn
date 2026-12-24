# -*- coding: utf-8 -*-
"""再追加一批职业（自动去重、自动校验前置模块）

用法：python add_occupations2.py
"""

import json
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "occupations.json"

NEW = [
    {
        "name": "入殓师",
        "category": "职业技能",
        "aliases": ["遗体整容师", "殡葬师", "殡仪服务员", "殡葬礼仪师", "遗体防腐整容师", "殡葬"],
        "intro": "让逝者体面地离开：消毒隔离是底线，缝合修复与化妆是硬手艺，家属的情绪也要接得住。",
        "jobs": ["殡仪馆遗体整容师", "殡葬服务公司入殓服务", "遗体防腐与修复", "临终关怀机构"],
        "skills": [
            {"name": "遗体清洁与消毒防护", "hour": 30, "desc": "七步消毒流程、个人防护、遗体搬运与体位", "pre": [], "books": ["《遗体整容技术》"]},
            {"name": "遗体修复与整容", "hour": 40, "desc": "创口缝合、面部塑形、骨骼复位与固定", "pre": ["遗体清洁与消毒防护"], "books": ["《遗体防腐整容学》"]},
            {"name": "防腐与遗体保存", "hour": 25, "desc": "防腐液配制、动脉灌注、低温与干冰保存", "pre": ["遗体修复与整容"], "books": ["《遗体防腐技术》"]},
            {"name": "遗体化妆与形象复原", "hour": 30, "desc": "肤色校正、五官修整、发型与着装整理", "pre": ["遗体修复与整容"], "books": ["《殡葬化妆造型》"]},
            {"name": "殡葬礼仪与家属沟通", "hour": 25, "desc": "告别仪式流程、民俗禁忌、哀伤抚慰与心理调适", "pre": ["遗体清洁与消毒防护"], "books": ["《殡葬礼仪实务》"]},
        ],
    },
    {
        "name": "养老护理员",
        "category": "职业技能",
        "aliases": ["养老护理", "护老员", "老年照护", "养老照护", "养老院护理"],
        "intro": "照顾的是人也是尊严：翻身拍背、喂饭服药、康复活动，都需要规范动作和耐心。",
        "jobs": ["养老院/护理院护理员", "居家上门照护", "社区日间照料中心", "康复机构助理"],
        "skills": [
            {"name": "老年人生理与心理特点", "hour": 25, "desc": "衰老变化、常见慢病、认知症表现", "pre": [], "books": ["《老年护理学》"]},
            {"name": "生活照护与体位转移", "hour": 35, "desc": "助浴助餐、翻身拍背、轮椅与床椅转移", "pre": ["老年人生理与心理特点"], "books": ["《养老护理员（基础知识）》"]},
            {"name": "基础医疗照护", "hour": 30, "desc": "生命体征测量、给药协助、压疮与管路护理", "pre": ["生活照护与体位转移"], "books": ["《养老护理员（技能）》"]},
            {"name": "康复活动与失能照护", "hour": 25, "desc": "关节活动训练、吞咽障碍喂食、防跌倒", "pre": ["基础医疗照护"], "books": ["《老年康复护理》"]},
            {"name": "沟通安抚与应急处置", "hour": 25, "desc": "认知症沟通、噎食与跌倒急救、家属沟通", "pre": ["基础医疗照护"], "books": ["《老年人急救与照护》"]},
        ],
    },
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
