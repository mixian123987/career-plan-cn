# -*- coding: utf-8 -*-
"""离线逻辑自检：抽出 dist/index.html 内联脚本，用极简 DOM 桩在 node 里跑一遍。

用法：python check_majors.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
HTML = BASE / "dist" / "index.html"
JS = BASE / "_check_majors.js"
NODE = "node"

html = HTML.read_text(encoding="utf-8")
m = re.search(r"<script>(.*?)</script>", html, re.S)
if not m:
    sys.exit("找不到 <script> 块")
script = m.group(1)

stub = r"""
function mkNode(){
  return {
    className:'', textContent:'', value:'', title:'', placeholder:'', style:{},
    innerHTML:'', dataset:{}, classList:{toggle(){}},
    children:[],
    appendChild(c){ this.children.push(c); return c; },
    addEventListener(){}, focus(){}, offsetTop:0
  };
}
const nodes = {};
global.document = {
  querySelector(s){ return nodes[s] || (nodes[s] = mkNode()); },
  querySelectorAll(){ return []; },
  createElement(){ return mkNode(); },
  createDocumentFragment(){ return mkNode(); }
};
global.window = { scrollTo(){}, open(){} };
"""

test = r"""
/* ---- 自检 ---- */
const out = [];
out.push('OCC=' + OCC.length + ' MAJORS=' + MAJORS.length);
out.push('学科带kind=' + OCC.filter(o => o.kind === '学科').length);

// 专业匹配
['计算机科学与技术','计科','临床医学','法学','会计','动物医学','兽医专业','不存在的专业XYZ'].forEach(n => {
  const r = resolveMajor(n);
  out.push('major ' + n + ' -> ' + (r ? r.name + '/' + r.terms.length + '学期' : 'null'));
});

// 每个专业 4 年 8 学期（或 5 年 10 学期）
let bad = [];
MAJORS.forEach(m => {
  const expect = m.years * 2;
  if (m.terms.length !== expect) bad.push(m.name + ':学期数' + m.terms.length + '≠' + expect);
  m.terms.forEach(t => { if (!t.courses.length) bad.push(m.name + '/' + t.term + ' 空'); });
  const set = new Set(m.terms.map(t => t.term));
  if (set.size !== m.terms.length) bad.push(m.name + ':学期名重复');
});
out.push('结构问题: ' + (bad.length ? bad.join(' | ') : '无'));

// 渲染跑一遍
switchMode('major');
out.push('mode placeholder: ' + nodes['#q'].placeholder);
out.push('go button: ' + nodes['#go'].textContent);
out.push('majorCount: ' + nodes['#majorCount'].textContent);
out.push('chips: ' + nodes['#list'].children.length);

renderTimetable(MAJORS[0]);
const res = nodes['#result'];
out.push('result head: ' + (res.children[0] && res.children[0].children[0] ? res.children[0].children[0].innerHTML : '??'));

switchMode('career');
out.push('career chips: ' + nodes['#list'].children.length);

// 职业/学科自动排课全覆盖检查
autoBad = [];
OCC.forEach(o => {
  c = autoTerms(o.skills);
  if (!c.length || c.length > 8) autoBad.push(o.name + ':学期' + c.length);
  flat = c.reduce((n, x) => n + x.length, 0);
  if (flat !== o.skills.length) autoBad.push(o.name + ':模块数' + flat + '≠' + o.skills.length);
});
out.push('自动排课问题: ' + (autoBad.length ? autoBad.slice(0, 6).join(' | ') : '无（全部 ' + OCC.length + ' 条可排）'));
const dist = {};
OCC.forEach(o => { k = autoTerms(o.skills).length; dist[k] = (dist[k] || 0) + 1; });
out.push('自动排课学期数分布: ' + JSON.stringify(dist));
renderAuto(OCC[0]);
out.push('renderAuto 跑通: ' + (nodes['#result'].children.length > 0));
MAJORS.forEach(m => { renderTimetable(m); });
out.push('renderTimetable 全部跑通: true');

// 知识点识别（输入知识点 → 认出属于哪个学科）
['傅里叶变换','矩阵','中心极限定理','边缘检测','链表','反向传播','混凝土','无菌','咖啡萃取','染发','三次握手','PID','贝叶斯','哈希表','定积分','药代动力学','合同法','拉花','舆情分析','高等数学','ZZZ不存在'].forEach(n => {
  const kp = findKnowledge(n);
  out.push('知识点 ' + n + ' -> ' + (kp.length ? kp.slice(0, 3).map(h => h.occ.name + '《' + h.raw + '》' + h.score + 'x' + h.n).join(' / ') : '无'));
});
console.log(out.join('\n'));
"""

JS.write_text(stub + script + test, encoding="utf-8")
r = subprocess.run([NODE, str(JS)], capture_output=True, text=True, encoding="utf-8")
print(r.stdout)
if r.stderr.strip():
    print("[stderr]")
    print(r.stderr[:2000])
