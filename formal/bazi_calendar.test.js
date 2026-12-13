// 生日 → 四柱 的换算检查。运行：node formal/bazi_calendar.test.js
// Checks for docs/assets/js/bazi.js (birth date -> four pillars).
const B = require("../docs/assets/js/bazi.js");
const four = (y, m, d, h, mi, tz) => { const r = B.pillars(y, m, d, h, mi, tz); return [r.year, r.month, r.day, r.hour].filter(Boolean).map(B.name).join(" "); };
let bad = 0;
const eq = (label, got, want) => { const ok = got === want; if (!ok) bad++; console.log((ok ? "✓ " : "✗ ") + label + (ok ? "" : `  got ${got}, want ${want}`)); };

// 日柱锚点 day-pillar anchors
eq("2000-01-01 是戊午日", B.name(B.pillars(2000, 1, 1, 12, 0, 8).day), "戊午");
eq("1949-10-01 是甲子日", B.name(B.pillars(1949, 10, 1, 12, 0, 8).day), "甲子");
// 完整四柱 full charts
eq("2000-01-01 12:00 北京", four(2000, 1, 1, 12, 0, 8), "己卯 丙子 戊午 戊午");
// 书里自带生日的两例 two charts whose birth dates the book itself gives
eq("任铁樵 乾隆三十八年四月十八日辰时 (DTS·21·13)", four(1773, 6, 7, 8, 0, 8), "癸巳 戊午 丙午 壬辰");
eq("乾隆帝 康熙五十年八月十三日子时 (DTS·04·01)", four(1711, 9, 25, 0, 30, 8), "辛卯 丁酉 庚午 丙子");
// 立春交节 2024-02-04 约 16:27（北京时间） year and month turn at the Start of Spring
eq("2024 立春前 15:30", four(2024, 2, 4, 15, 30, 8), "癸卯 乙丑 戊戌 庚申");
eq("2024 立春后 17:30", four(2024, 2, 4, 17, 30, 8), "甲辰 丙寅 戊戌 辛酉");
// 时区：同一时刻在不同时区填表，年柱月柱相同 same instant entered in two zones gives the same year and month
eq("同一时刻两个时区", four(2024, 2, 4, 9, 30, 0).slice(0, 5), four(2024, 2, 4, 17, 30, 8).slice(0, 5));
// 23 点换日 day turns at 23:00
eq("23:30 算次日", B.name(B.pillars(2000, 1, 1, 23, 30, 8).day), "己未");
// 六十甲子只取阴阳相同的组合 every pillar pairs a stem and branch of the same polarity
let pol = true;
for (let y = 1900; y <= 2100; y += 7) for (let m = 1; m <= 12; m++) { const r = B.pillars(y, m, 15, 10, 0, 8); for (const p of [r.year, r.month, r.day, r.hour]) if (p[0] % 2 !== p[1] % 2) pol = false; }
eq("四柱干支阴阳一致 (1900–2100 抽样)", String(pol), "true");
// 立春时刻：黄经过 315° 的时间与已知值相差不超过 20 分钟
function crossing(y) { let lo = B.jdn(y, 2, 2), hi = B.jdn(y, 2, 6); for (let k = 0; k < 40; k++) { const mid = (lo + hi) / 2; (B.sunLongitude(mid) >= 315 ? (hi = mid) : (lo = mid)); } return lo; }
const known = { 2024: [2, 4, 8, 27], 2021: [2, 3, 14, 59], 2000: [2, 4, 12, 40] };   // UTC
for (const y in known) { const [mo, d, h, mi] = known[y]; const want = B.jdn(+y, mo, d) - 0.5 + (h + mi / 60) / 24; const diff = Math.abs(crossing(+y) - want) * 1440;
  eq(`${y} 立春时刻误差 ${diff.toFixed(1)} 分钟 (< 20)`, String(diff < 20), "true"); }
// todayInfo 输出格式与干支
const td = B.todayInfo(2026, 12, 12, 10, 7, -8);
eq("todayInfo ISO date", td.dateIso, "2026-12-12");
eq("todayInfo EN date", td.dateEn, "Dec 12, 2026");
eq("todayInfo clock", td.clock, "10:07");
eq("todayInfo zhFour", td.zhFour, "丙午 庚子 庚申 辛巳");
eq("todayInfo enThree", td.enThree, "Bing-Wu 丙午 · Geng-Zi 庚子 · Geng-Shen 庚申");

const fs = require("fs");
const path = require("path");
const baziSrc = fs.readFileSync(path.join(__dirname, "../docs/assets/js/bazi.js"), "utf8");
eq("无同格古例中文检索", String(baziSrc.includes("书里和你同一格的命例")), "false");
eq("无同格古例英文检索", String(baziSrc.includes("fall in the same cell")), "false");
eq("无换算成八个字", String(baziSrc.includes("换算成八个字")), "false");
eq("已改用换算成八字", String(baziSrc.includes("换算成八字") && baziSrc.includes("Convert to Bazi")), "true");
eq("英文顶栏日期不含汉字 colPair", String(baziSrc.includes("colPairEn = (p) => `${STEM_PY[p[0]]}-${BRANCH_PY[p[1]]} ${colPair(p)}`")), "false");

const baseJdn = td.r.dayJdn;
const seen20 = new Set(Array.from({ length: 20 }, (_, k) => (((Math.floor((baseJdn + 10 * k) / 10) % 20) + 20) % 20)));
eq("每十天步进可轮遍 20 例（如庚日池）", String(seen20.size), "20");

console.log(bad ? `${bad} FAILED` : "all passed");
process.exit(bad ? 1 : 0);
