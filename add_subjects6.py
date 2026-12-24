# -*- coding: utf-8 -*-
"""学科补充：C++ 与 Python 进阶（2 门）

Python 基础已有「Python程序设计」，这里补 C++ 完整路线和 Python 进阶。

用法：python add_subjects6.py
"""

import json
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "occupations.json"

C = "计算机"


def sk(name, hour, desc, pre, books):
    return {"name": name, "hour": hour, "desc": desc, "pre": pre, "books": books}


NEW = [
    {"name": "C++程序设计", "kind": "学科", "category": C,
     "aliases": ["C++", "CPP", "C加加", "C++语言", "C++编程", "C++开发"],
     "intro": "性能与抽象兼顾的语言：从语法到面向对象，再到内存模型、STL 和工程构建。",
     "jobs": ["C++ 开发工程师", "游戏客户端", "嵌入式开发", "量化开发", "基础架构"],
     "skills": [
        sk("基础语法与类型系统", 35, "编译链接流程、基本类型与 sizeof、const 与 auto、输入输出流", [],
           ["《C++ Primer》"]),
        sk("函数、引用与命名空间", 30, "值传递与引用传递、默认参数与重载、内联、作用域与命名空间", ["基础语法与类型系统"],
           ["《C++ Primer》"]),
        sk("类与面向对象", 40, "构造与析构、拷贝与移动语义、运算符重载、继承与多态、虚函数表", ["函数、引用与命名空间"],
           ["《C++ Primer》"]),
        sk("指针、内存与 RAII", 40, "栈与堆、new/delete、智能指针、RAII 与异常安全、内存泄漏排查", ["类与面向对象"],
           ["《Effective C++》"]),
        sk("STL 容器与算法", 40, "vector/map/unordered_map、迭代器与失效、算法库、lambda 与仿函数", ["指针、内存与 RAII"],
           ["《STL源码剖析》"]),
        sk("模板与工程实践", 35, "函数与类模板、模板特化、CMake 构建、gdb 调试、ASan 与性能分析", ["STL 容器与算法"],
           ["《C++ Templates》"]),
     ]},

    {"name": "Python进阶与工程实践", "kind": "学科", "category": C,
     "aliases": ["Python进阶", "Python高级", "Python工程实践", "Python工程化"],
     "intro": "基础会写之后的事：迭代器、装饰器、类型标注、并发、测试、打包和发布。",
     "jobs": ["Python 后端", "数据工程", "自动化与运维", "算法工程", "脚本工具开发"],
     "skills": [
        sk("迭代器与生成器", 30, "可迭代协议、yield 与惰性求值、itertools、生成器表达式", [],
           ["《流畅的Python》"]),
        sk("装饰器与上下文管理器", 30, "闭包与高阶函数、带参装饰器、with 与资源管理、functools", ["迭代器与生成器"],
           ["《流畅的Python》"]),
        sk("类型标注与代码规范", 30, "typing 与泛型、Optional 与 Union、mypy 检查、ruff/black 格式化", ["装饰器与上下文管理器"],
           ["《Python类型注解》"]),
        sk("并发与异步", 35, "GIL 与多线程、multiprocessing、asyncio 事件循环、线程池与协程选择", ["类型标注与代码规范"],
           ["《流畅的Python》"]),
        sk("测试、打包与发布", 30, "pytest 与夹具、venv 与依赖管理、pyproject 与 Poetry、打包发布与 CI", ["并发与异步"],
           ["《Python测试驱动开发》"]),
     ]},
]


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    occ = data["occupations"]

    names = {o["name"] for o in occ}
    alias = set()
    for o in occ:
        alias.update(o.get("aliases", []))

    added, skipped, dropped = [], [], []
    for item in NEW:
        if item["name"] in names:
            skipped.append(item["name"])
            continue
        skill_names = {s["name"] for s in item["skills"]}
        for s in item["skills"]:
            for p in s.get("pre", []):
                if p and p not in skill_names:
                    raise SystemExit(f"[前置写错] {item['name']} / {s['name']} -> {p}")
        kept = []
        for a in item.get("aliases", []):
            if a in names or a in alias:
                dropped.append(f"{item['name']}::{a}")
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
    print(f"新增学科 {len(added)} 个：{'、'.join(added)}")
    if skipped:
        print(f"已存在跳过：{'、'.join(skipped)}")
    if dropped:
        print(f"别名冲突已剔除：{'、'.join(dropped)}")
    print(f"现在共 {len(occ)} 个条目，{modules} 个模块")


if __name__ == "__main__":
    main()
