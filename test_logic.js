const fs = require('fs');
const path = 'C:/Users/Administrator/Desktop/learning-plan-backend/';

const js = fs.readFileSync(path + '_check.js', 'utf8');
const cut = js.indexOf('function courseLinks');
const head = js.slice(0, cut);          // RAW + resolve + topo + splitStages
const DATA = JSON.parse(fs.readFileSync(path + 'occupations.json', 'utf8'));

const fn = new Function(head + '\nreturn {resolve:resolve, topo:topo, splitStages:splitStages, OCC:OCC};');
const lib = fn();

function plan(name, weekly) {
  const occ = lib.resolve(name);
  if (!occ) return null;
  const sorted = lib.topo(occ.skills);
  const stages = lib.splitStages(sorted, weekly);
  return {
    career: occ.name,
    hour: sorted.reduce((n, s) => n + s.hour, 0),
    week: stages.reduce((n, s) => n + s.stage_week, 0),
    stages: stages.length,
    order: sorted.map(s => s.name)
  };
}

const cases = ['园艺', '智驾', '座舱', '畜牧', '牙医', '烘焙', '空乘', '中医', 'GIS', '电工', '股票', '老师', '公务员', '自动驾驶', 'ADAS', '车机', '路测', 'ECU', '花卉', '不在库里的职业'];
cases.forEach(c => {
  const r = plan(c, 10);
  console.log(r ? `「${c}」-> ${r.career}  ${r.hour}h / ${r.week}周 / ${r.stages}阶段` : `「${c}」-> 未收录`);
});

console.log('\n--- 园艺 前 3 个模块顺序（应与前置逻辑一致）---');
console.log(plan('园艺', 10).order.slice(0, 3).join(' -> '));

console.log('\n--- 智能驾驶 阶段分布（每周10h）---');
const g = plan('智驾', 10);
console.log('总阶段', g.stages, '总周', g.week);

const all = DATA.occupations;
console.log('\n职业数', all.length, '模块数', all.reduce((n, o) => n + o.skills.length, 0));
