"""Build one indicator page of the opening half-hour screen from its result JSON.
py -3.14 -I -X utf8 open30_page_v1.py <result json> <out html> <page no> <title> <rule html> <zones e.g. 25,80> <ymin,ymax of indicator>"""
import json, sys, html

R = json.load(open(sys.argv[1], encoding="utf-8")); OUT, PAGE, NAME, RULE = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
WINLBL = sys.argv[8] if len(sys.argv) > 8 else "opening half-hour (09:31-10:00 calls)"
ZONES = [float(z) for z in sys.argv[6].split(",") if z]
P = R["periods"]; PASS = R["PASS"]
if sys.argv[7] == "auto":
    vv = [b["v"] for e in R["examples"].values() for b in e["bars"] if b["v"] == b["v"]]
    YR = [min(vv + ZONES), max(vv + ZONES)]
else:
    YR = [float(z) for z in sys.argv[7].split(",")]


def pct(v, d=3):
    return "—" if v is None else f"{v:+.{d}f}%"


def cls(v):
    return "" if v is None else ("pos" if v > 0 else "neg" if v < 0 else "")


rows = ""
for p in ("2016-19", "2020-23"):
    r = P[p]
    for k in (1, 3, 5, 10):
        rows += (f"<tr><td>{p if k == 1 else ''}</td><td class='n'>{k} min</td><td class='n'>{r['hit' + str(k)]:.1f}%</td>"
                 f"<td class='n {cls(r['mean' + str(k)])}'>{pct(r['mean' + str(k)])}</td><td class='n'>{pct(r['rand' + str(k) + '_mean'])}</td>"
                 f"<td class='n'>{pct(r['rand' + str(k) + '_p95'])}</td><td>{'<span class=\"ok\">beats random</span>' if r['beats' + str(k)] else '<span class=\"no\">no</span>'}</td></tr>")
yrs = "".join(f"<tr><td>{y}</td><td class='n'>{v['n']}</td><td class='n'>{v['hit5']:.1f}%</td><td class='n {cls(v['mean5'])}'>{pct(v['mean5'])}</td>"
              f"<td class='n {cls(v['mean10'])}'>{pct(v['mean10'])}</td></tr>" for y, v in sorted(R["years"].items()))
split = "".join(f"<tr><td>{p}</td><td>{nm}</td><td class='n'>{P[p]['n_' + key]}</td><td class='n'>{P[p][key + '_hit5'] or 0:.1f}%</td>"
                f"<td class='n {cls(P[p][key + '_mean5'])}'>{pct(P[p][key + '_mean5'])}</td><td class='n {cls(P[p][key + '_mean10'])}'>{pct(P[p][key + '_mean10'])}</td></tr>"
                for p in ("2016-19", "2020-23") for key, nm in (("up", "calls up"), ("down", "calls down")))
sc = R["spot_check"]
best10 = max(P[p]["mean10"] for p in P)
verdict = "PASS" if PASS else "FAIL"
DATA = json.dumps(dict(P={p: {k: P[p][k] for k in P[p] if k.startswith(("mean", "rand"))} for p in P}, EX=R["examples"], Z=ZONES, YR=YR), separators=(",", ":"))
page = f"""<title>Screen {PAGE}: {html.escape(NAME)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Same instrument-panel layout as Page 0: verdict first, then the numbers, then the examples. */
:root{{--bg:#f6f7f9;--panel:#fff;--fg:#17202b;--mut:#5c6878;--line:#dde2e8;--accent:#1f5fbf;--up:#178a52;--down:#c23b32;--mark:#b26b00;--soft:#eaf0fa;--band:#cfd8e6;
--sans:"IBM Plex Sans",system-ui,"Segoe UI",sans-serif;--mono:"IBM Plex Mono",ui-monospace,Consolas,monospace}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#11161d;--panel:#18202a;--fg:#e6ebf1;--mut:#97a3b3;--line:#2a3542;--accent:#6ea2ff;--up:#45c483;--down:#f0776c;--mark:#f0b04a;--soft:#1c2a3f;--band:#33445c;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#11161d;--panel:#18202a;--fg:#e6ebf1;--mut:#97a3b3;--line:#2a3542;--accent:#6ea2ff;--up:#45c483;--down:#f0776c;--mark:#f0b04a;--soft:#1c2a3f;--band:#33445c;color-scheme:dark}}
body{{background:var(--bg);color:var(--fg);font:15px/1.55 var(--sans);margin:0}}
.wrap{{max-width:900px;margin:0 auto;padding-block:28px 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:20px}}
h1{{font-size:27px;line-height:1.2;margin:0;font-weight:600;text-wrap:balance}} h2{{font-size:18px;margin:0 0 8px;font-weight:600}}
p{{margin:0 0 10px;max-width:70ch}} .sub{{color:var(--mut)}} .eyebrow{{font:500 12px var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}}
section{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px 18px 14px;min-width:0}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:14px}} th,td{{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left}}
th{{font-weight:600;color:var(--mut);font-size:12px}} td.n{{text-align:right;font-family:var(--mono)}} .scroll{{overflow-x:auto}}
.pos{{color:var(--up)}} .neg{{color:var(--down)}} .ok{{color:var(--up);font-weight:600}} .no{{color:var(--mut)}}
.verdict{{display:flex;flex-wrap:wrap;gap:14px;align-items:center}}
.pill{{font:600 15px var(--mono);padding:6px 14px;border-radius:999px;border:2px solid currentColor}}
.pill.FAIL{{color:var(--down)}} .pill.PASS{{color:var(--up)}}
.rule{{border-left:3px solid var(--accent);padding:8px 12px;background:var(--soft);border-radius:0 8px 8px 0;margin:6px 0 10px}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}
.ex{{border:1px solid var(--line);border-radius:8px;padding:10px;min-width:0}} .ex h3{{font:500 13px var(--mono);margin:0 0 4px}}
svg{{width:100%;height:auto;display:block}} .mono{{font-family:var(--mono)}}
</style>
<div class="wrap">
<header><div class="eyebrow">Screen page {PAGE} · {WINLBL} · SPY 1-minute</div>
<h1>{html.escape(NAME)}</h1><p class="sub">Method and pass rule: Page 0, <a href="https://claude.ai/artifact/5vfQLF7exnfVfz99hq7Zxv">Opening Half-Hour Screen</a>. 2024-2025 not opened. Research, not advice.</p></header>
<section class="verdict"><span class="pill {verdict}">{verdict}</span>
<p style="margin:0">{"Beats random in both 2016-19 and 2020-23." if PASS else "Does not beat random calls in both periods, so it stops here."}
Its best average move in the called direction is <b>{pct(best10)}</b> after 10 minutes, against roughly 0.05-0.10% that a same-day option needs.</p></section>
<section><h2>The rule (filed before the results)</h2><div class="rule">{RULE}</div>
<p class="sub">Calls: {P['2016-19']['n']:,} in 2016-19 ({P['2016-19']['n_up']:,} up / {P['2016-19']['n_down']:,} down) and {P['2020-23']['n']:,} in 2020-23 ({P['2020-23']['n_up']:,} / {P['2020-23']['n_down']:,}).</p></section>
<section><h2>Average move in the called direction vs random calls</h2>
<p class="sub">Bars: the indicator's average move after each call (a call up followed by a fall counts as negative). Grey band: where 90% of 1,000 random sets of the same calls land (5th to 95th). To pass it must sit above the band at 5 or 10 minutes in both periods.</p>
<svg id="cmp" viewBox="0 0 760 250" role="img" aria-label="average move after calls versus the random band, per horizon and period"></svg>
<div class="scroll" style="margin-top:10px"><table><thead><tr><th>Period</th><th>After</th><th>Hit rate</th><th>Avg move, called way</th><th>Random avg</th><th>Random 95th</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="grid2"><div><h2>By year</h2><div class="scroll"><table><thead><tr><th>Year</th><th>Calls</th><th>Hit 5 min</th><th>Avg 5 min</th><th>Avg 10 min</th></tr></thead><tbody>{yrs}</tbody></table></div></div>
<div><h2>Calls up vs calls down</h2><div class="scroll"><table><thead><tr><th>Period</th><th>Side</th><th>Calls</th><th>Hit 5 min</th><th>Avg 5 min</th><th>Avg 10 min</th></tr></thead><tbody>{split}</tbody></table></div></div></section>
<section><h2>Four ordinary mornings</h2><p class="sub">Picked at random: two calls that worked and two that did not (crash days of March 2020 left out so they are typical). Orange line: the call; circles: 1 / 3 / 5 / 10 minutes later.</p>
<div class="grid2" id="exs"></div></section>
<section><h2>Spot check of one call</h2><p>{sc['date']}, bar {sc['m'] // 60}:{sc['m'] % 60:02d}: the last eight closes were <span class="mono">{", ".join(f"{x:.2f}" for x in sc['closes'])}</span>.
The indicator moved from <span class="mono">{sc['prev']}</span> to <span class="mono">{sc['value']}</span>, which makes a call <b>{"up" if sc['call'] > 0 else "down"}</b> under the rule.</p></section>
</div>
<script>
const D={DATA};
(function(){{const NS='http://www.w3.org/2000/svg',s=document.getElementById('cmp');
const H=[1,3,5,10],per=['2016-19','2020-23'],vals=[];per.forEach(p=>H.forEach(k=>{{const r=D.P[p];vals.push(r['mean'+k],r['rand'+k+'_p95'],r['rand'+k+'_p5']);}}));
const lo=Math.min(0,...vals)*1.2,hi=Math.max(...vals)*1.2,L=64,R=748,T=16,B=200,y=v=>T+(hi-v)/(hi-lo)*(B-T);
const el=(t,a,x)=>{{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(x!=null)e.textContent=x;s.appendChild(e);return e;}};
for(let i=0;i<=4;i++){{const v=lo+(hi-lo)*i/4;el('line',{{x1:L,x2:R,y1:y(v),y2:y(v),stroke:'var(--line)'}});el('text',{{x:L-6,y:y(v)+4,'text-anchor':'end','font-size':11,fill:'var(--mut)','font-family':'IBM Plex Mono,monospace'}},(v>=0?'+':'')+v.toFixed(3)+'%');}}
el('line',{{x1:L,x2:R,y1:y(0),y2:y(0),stroke:'var(--mut)'}});
const gw=(R-L)/8;per.forEach((p,pi)=>H.forEach((k,hi_)=>{{const r=D.P[p],cx=L+gw*(pi*4+hi_)+gw/2;
el('rect',{{x:cx-gw*0.32,y:y(r['rand'+k+'_p95']),width:gw*0.64,height:Math.max(1,y(r['rand'+k+'_p5'])-y(r['rand'+k+'_p95'])),fill:'var(--band)',rx:3}});
const m=r['mean'+k];el('rect',{{x:cx-gw*0.16,y:Math.min(y(m),y(0)),width:gw*0.32,height:Math.max(1,Math.abs(y(m)-y(0))),fill:m>=0?'var(--up)':'var(--down)'}});
el('text',{{x:cx,y:B+16,'text-anchor':'middle','font-size':11,fill:'var(--mut)','font-family':'IBM Plex Mono,monospace'}},k+'m');}}));
per.forEach((p,pi)=>el('text',{{x:L+gw*(pi*4+2),y:B+36,'text-anchor':'middle','font-size':12,fill:'var(--fg)','font-weight':600}},p));}})();
(function(){{const box=document.getElementById('exs'),NS='http://www.w3.org/2000/svg';
Object.entries(D.EX).forEach(([k,e])=>{{const d=document.createElement('div');d.className='ex';
const res=e.s.map((v,i)=>['1','3','5','10'][i]+'m '+(v>=0?'+':'')+v.toFixed(3)+'%').join(' · ');
d.innerHTML='<h3></h3><p class="sub" style="margin:0 0 6px;font-size:13px"></p>';d.querySelector('h3').textContent=k+' · call '+(e.call>0?'up':'down');d.querySelector('p').textContent=res;
const s=document.createElementNS(NS,'svg');s.setAttribute('viewBox','0 0 400 210');d.appendChild(s);box.appendChild(d);
const B=e.bars,L=8,R=392,T=8,PH=118,RT=140,RH=56,st=(R-L)/B.length;const lo=Math.min(...B.map(b=>b.l)),hi=Math.max(...B.map(b=>b.h));
const y=v=>T+(hi-v)/(hi-lo||1)*PH,yr=v=>RT+(D.YR[1]-v)/(D.YR[1]-D.YR[0])*RH,x=i=>L+st*(i+0.5);
const el=(t,a)=>{{const q=document.createElementNS(NS,t);for(const z in a)q.setAttribute(z,a[z]);s.appendChild(q);return q;}};
D.Z.forEach(z=>el('line',{{x1:L,x2:R,y1:yr(z),y2:yr(z),stroke:'var(--line)','stroke-dasharray':'4 3'}}));
B.forEach((b,i)=>{{const c=b.c>=b.o?'var(--up)':'var(--down)';el('line',{{x1:x(i),x2:x(i),y1:y(b.h),y2:y(b.l),stroke:c}});
el('rect',{{x:x(i)-st*0.3,y:y(Math.max(b.o,b.c)),width:st*0.6,height:Math.max(1,Math.abs(y(b.o)-y(b.c))),fill:c}});}});
el('path',{{d:B.map((b,i)=>(i?'L':'M')+x(i).toFixed(1)+' '+yr(Math.max(D.YR[0],Math.min(D.YR[1],b.v))).toFixed(1)).join(' '),fill:'none',stroke:'var(--accent)','stroke-width':1.4}});
const si=B.findIndex(b=>b.m===e.sig_m);el('line',{{x1:x(si),x2:x(si),y1:T,y2:RT+RH,stroke:'var(--mark)','stroke-dasharray':'3 3'}});
[1,3,5,10].forEach(q=>{{const b=B[si+q];if(b)el('circle',{{cx:x(si+q),cy:y(b.c),r:3,fill:'none',stroke:'var(--mark)','stroke-width':1.5}});}});}});}})();
</script>"""
open(OUT, "w", encoding="utf-8").write(page); print("written", OUT, len(page), "bytes")
