# 职业 · 学科 · 专业四年课表规划

一个纯静态单页工具：输入职业、学科或专业，立刻得到学习路线或按学期排好的课表。
不需要服务器，不需要数据库，数据全部内嵌在一个 HTML 里，手机、电脑都能直接打开。

- 在线版（GitHub Pages）：https://mixian123987.github.io/career-plan-cn/
- 在线版（Netlify）：https://career-plan-cn.netlify.app

## 有什么

| 模式 | 输入 | 输出 |
| --- | --- | --- |
| 学习路线 | 职业 / 学科（431 条） | 按每周学时切成若干阶段，含学时、视频课、教材链接 |
| 专业四年课表 | 专业（32 条） | 大一上到大四下（五年制到五年级）逐学期课程 |
| 职业/学科学期安排 | 上面 431 条任一 | 把已有模块按顺序铺到各学期 |
| 知识点反查 | 记不清属于哪门课的词，如「链表」「傅里叶变换」「混凝土」 | 先认出它属于哪个学科/专业（多个就列出来让你挑），再按那个学科出路线 |

知识点反查怎么认：先看条目标题和别名，再看 2161 个模块的名字，最后看每个模块的说明文字里有没有这个词；都没有就查内置的口语对照表（约 200 条，如「拉花」→ 咖啡师、「三次握手」→ 计算机网络）。全部在浏览器本地算，不联网。

带 📘 的是学科课程，带 🎓 的是有手写培养方案的专业。

## 目录结构

```
static_template.html   页面模板（含 __DATA__ 占位）
occupations.json       413 条职业/学科 + 2070 个知识模块
majors.json            32 个专业的四年课表（1079 门课）
make_static.py         打包：读两个 json → 生成 dist/index.html 与 docs/index.html
add_*.py               扩充数据用的脚本（加职业、加学科、加专业）
check_majors.py        离线自检（node 里跑一遍页面逻辑，校验学期数/模块数）
docs/index.html        GitHub Pages 入口
```

## 本地生成

```powershell
python make_static.py
```

## 部署（两个站点一次更新）

两个线上站点吃的是同一份文件：

| 站点 | 来源 | 怎么触发更新 |
| --- | --- | --- |
| GitHub Pages | 本仓库 `main` 分支的 `/docs` | push 后自动，约 1 分钟 |
| Netlify | 已连接本仓库，分支 `main`、发布目录 `docs`、无构建命令 | push 后自动，约 1 分钟 |

日常更新只有一步：双击 **`更新两边.bat`**（内容 = `python make_static.py` → `git add/commit` → `git push`）。

手动等价命令：

```powershell
python make_static.py
& "C:\Program Files\Git\cmd\git.exe" add -A
& "C:\Program Files\Git\cmd\git.exe" commit -m "update: rebuild site"
& "C:\Program Files\Git\cmd\git.exe" push origin main
```

两个站点各自的开关位置：

- GitHub Pages：仓库 **Settings → Pages**，Source 选 `Deploy from a branch`、`main` / `/docs`
- Netlify：**Project configuration → Build & deploy → Branches / Build settings**（Branch `main`、Publish directory `docs`、Build command 留空）

换新电脑时：

1. 装 Git 和 Python
2. `git clone https://github.com/mixian123987/career-plan-cn.git`
3. 以后照旧跑 `更新两边.bat`

`deploy_github.ps1` 只在“仓库还没建”时用（建仓 + 首次 push + 打开 Pages），日常更新不需要它。

## 加数据

- 加职业/学科：仿 `add_subjects4.py` 写一个脚本，跑一下就行；`pre` 必须指向同条目内已存在的模块名。
- 加专业课表：仿 `add_majors2.py`，每个专业给 8 个学期（五年制 10 个），跑 `python add_majors2.py` 再 `python make_static.py`。

## 说明

课表为典型培养方案参考，不同学校有差异，以教务处培养方案为准。
