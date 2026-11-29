import os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(dst), exist_ok=True)
s = open(src, encoding="utf8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)


def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]


rep("<title>SPY Replay Desk</title>", "<title>Teach-back Desk</title>")
rep("<h1>SPY Replay Desk</h1>", "<h1>Teach-back Desk</h1>")
rep("Decisions are not being saved in this view", "Grades are not being saved in this view")
rep('<p class="note">Real SPY prices;', '<p class="note">Real SPY candles (SPX moves the same %);')
rep("Make your call ↓", "Grade my call ↓")
rep("</style>", """.cc{display:flex;gap:10px;align-items:flex-start;margin:4px 0 8px} .cc .badge{font-size:14px;padding:4px 12px} .csum{font-size:13px}
.cb{color:#ff8f93} .cs{color:#7ee2a8} .ch{color:var(--mut)} .cr{margin:0 0 6px;padding-left:18px;font:12px/1.45 var(--mono)} .cr li{margin:3px 0}
</style>""")
cut('<div class="card" id="ticket">', '<div class="card rec"', '''<div class="card" id="ticket">
        <div class="lbl">Claude's call at <span id="nowLbl" class="mono">--:--</span> (SPY <span id="nowPx" class="mono">—</span>)</div>
        <div id="cc" class="cc"></div>
        <div class="lbl">Claude's reading, timeframe by timeframe</div>
        <ul id="cr" class="cr"></ul>
        <div class="lbl">Grade the call</div>
        <div class="row" id="gCall"><button data-g="right" aria-pressed="false">Right</button><button data-g="partly" aria-pressed="false">Partly</button><button data-g="wrong" aria-pressed="false">Wrong</button></div>
        <div class="lbl">Grade the reasons</div>
        <div class="row" id="gWhy"><button data-g="right" aria-pressed="false">Right</button><button data-g="partly" aria-pressed="false">Partly</button><button data-g="wrong" aria-pressed="false">Wrong</button></div>
        <div class="lbl">What would you do? (optional)</div>
        <div class="dir" id="own"><button class="b" data-o="buy" aria-pressed="false">Buy</button><button class="h" data-o="hold" aria-pressed="false">Hold</button><button class="s" data-o="sell" aria-pressed="false">Sell</button></div>
        <div class="lbl">What did I miss or read wrong?</div>
        <textarea id="note" placeholder="e.g. 1h is not oversold to me; I'd wait for the 5m candle to close; the daily trend matters more here"></textarea>
        <button class="go" id="lock" disabled>Save grade and reveal</button>
        <div id="res" class="res" hidden></div>
        <button id="next" class="go" hidden>Next chart</button>
      </div>
      ''')
rep('<div class="lbl">Your record</div>', '<div class="lbl">Your grades of Claude</div>')
rep('<span>decisions</span>', '<span>graded</span>')
rep('<span>right way (buy / sell)</span>', '<span>call marked Right</span>')
rep('<span>avg move your way</span>', '<span>Claude right way (trades)</span>')
rep('<th>#</th><th>Call</th><th>Hold</th><th>Move</th><th></th>', '<th>#</th><th>Claude</th><th>Your grade</th><th>Move</th><th></th>')
rep('Your decisions will list here as you make them.</td></tr></tbody>', 'Your grades will list here.</td></tr></tbody>')
cut("const pick=(sel,key,cast)", "// ---------- moments ----------", '''st.g={call:null,why:null,own:null};
const grp=(id,key,attr)=>document.querySelectorAll("#"+id+" button").forEach(b=>b.onclick=()=>{ if(st.revealed) return; st.g[key]=st.g[key]===b.dataset[attr]?null:b.dataset[attr];
  document.querySelectorAll("#"+id+" button").forEach(x=>x.setAttribute("aria-pressed",String(st.g[key]===x.dataset[attr]))); $("lock").disabled=!st.g.call; });
grp("gCall","call","g"); grp("gWhy","why","g"); grp("own","own","o");
''')
cut("async function loadMoment(){", "function moves(){", '''async function loadMoment(){ const free=st.index.filter(x=>!st.saved[x.id]); const nextIdx=free[0]||st.index[st.k % st.index.length]; if(!nextIdx){ $("ctx").textContent="No moments."; return; }
  if(!st.files[nextIdx.file]){ $("ctx").textContent="Loading candles…"; const r=await fetch(nextIdx.file); st.files[nextIdx.file]=await r.json(); }
  st.mom=st.files[nextIdx.file].find(x=>x.id===nextIdx.id); st.momIdx=nextIdx; st.revealed=false; st.g={call:null,why:null,own:null}; st.h=60; st.t0=Date.now(); st.tfSeen=new Set([st.tf]);
  document.querySelectorAll("#gCall button,#gWhy button,#own button").forEach(x=>x.setAttribute("aria-pressed","false")); $("note").value=""; $("lock").disabled=true; $("lock").hidden=false;
  $("res").hidden=true; $("next").hidden=true;
  const t=st.mom.t, hh=String(Math.floor(t/60)).padStart(2,"0"), mm=String(t%60).padStart(2,"0"); const px=st.mom.m1.c[st.mom.m1.c.length-1];
  $("nowLbl").textContent=hh+":"+mm+" New York, "+st.mom.dow; $("nowPx").textContent="$"+px.toFixed(2);
  const C=st.mom.claude, cc=$("cc"); cc.innerHTML=""; const bd=document.createElement("span"); bd.className="badge "+(C.dir==="buy"?"cb":C.dir==="sell"?"cs":"ch");
  bd.textContent=C.dir==="buy"?"BUY":C.dir==="sell"?"SELL":"HOLD"; const sm=document.createElement("div"); sm.className="csum"; sm.textContent=C.summary; cc.append(bd,sm);
  const ul=$("cr"); ul.innerHTML=""; C.reasons.forEach(r=>{ const li=document.createElement("li"); li.textContent=r; ul.appendChild(li); });
  $("ctx").textContent="Moment "+st.mom.id.slice(1)+" · "+st.mom.dow+" "+hh+":"+mm+" New York"; $("prog").textContent=Object.keys(st.saved).length+" of "+st.index.length+" graded"; draw(); }
''')
cut('$("lock").onclick=async()=>{', '$("next").onclick=', '''$("lock").onclick=async()=>{ if(!st.g.call||st.revealed) return; st.revealed=true; const C=st.mom.claude; st.h=C.h; const mv=moves(); const sgn=C.dir==="buy"?1:C.dir==="sell"?-1:0; const cm=sgn?mv["m"+C.h]*sgn:null;
  const rec={mid:st.mom.id, claude_dir:C.dir, claude_h:C.h, setup:C.setup, grade_call:st.g.call, grade_why:st.g.why, own:st.g.own, note:$("note").value.slice(0,1000),
    secs:Math.round((Date.now()-st.t0)/1000), tfs:[...st.tfSeen], t:st.mom.t, dow:st.mom.dow, px:mv.p0, m5:mv.m5, m15:mv.m15, m30:mv.m30, m60:mv.m60, hi:mv.hi, lo:mv.lo, claude_mine:cm, at:new Date().toISOString()};
  st.tf=1; document.querySelectorAll("[data-tf]").forEach(x=>x.setAttribute("aria-pressed",x.dataset.tf==="1")); draw();
  const res=$("res"); res.hidden=false; res.innerHTML=""; const head=document.createElement("div"); head.style.marginBottom="6px";
  if(sgn){ const good=cm>0; head.innerHTML=`<span class="badge ${good?"ok":"bad"}">${good?"Claude: right way":"Claude: wrong way"}</span> <span class="mono">${pc(cm)}</span> <span class="mut">after ${C.h} min</span>`; }
  else head.innerHTML='<span class="badge">Claude held</span> <span class="mut">here is what SPY did</span>';
  res.appendChild(head);
  const tb=document.createElement("table"); [["After 5 min",mv.m5],["After 15 min",mv.m15],["After 30 min",mv.m30],["After 60 min",mv.m60],["Highest in the hour",mv.hi],["Lowest in the hour",mv.lo]]
    .forEach(([k,v])=>{ const tr=document.createElement("tr"); const a=document.createElement("td"); a.textContent=k; const b=document.createElement("td"); b.className="n "+(v>0?"pos":v<0?"neg":""); b.textContent=pc(v); tr.append(a,b); tb.appendChild(tr); });
  res.appendChild(tb); const p=document.createElement("p"); p.className="note"; p.textContent="SPY's own moves from the last close before the call. Your grade was saved before the reveal."; res.appendChild(p);
  $("lock").hidden=true; $("next").hidden=false;
  if(st.col){ try{ await st.col.doc(st.mom.id).set(rec); }catch(e){ $("saveBanner").hidden=false; $("saveBanner").textContent="This grade could not be saved ("+(e&&e.code||"error")+"). Keep going; later ones may save."; } }
  else { st.saved[st.mom.id]=rec; renderRec(); } };
''')
cut("function renderRec(){", "// ---------- start ----------", '''function renderRec(){ const L=Object.values(st.saved).sort((a,b)=>String(a.at).localeCompare(String(b.at))); $("sN").textContent=L.length;
  $("sHit").textContent=L.length?Math.round(100*L.filter(r=>r.grade_call==="right").length/L.length)+"%":"—";
  const tr=L.filter(r=>r.claude_dir!=="hold"&&Number.isFinite(r.claude_mine)); $("sAvg").textContent=tr.length?Math.round(100*tr.filter(r=>r.claude_mine>0).length/tr.length)+"%":"—";
  const body=$("recBody"); body.innerHTML="";
  if(!L.length){ const r=document.createElement("tr"); const td=document.createElement("td"); td.colSpan=5; td.className="mut"; td.textContent="Your grades will list here."; r.appendChild(td); body.appendChild(r); return; }
  const G={right:"Right",partly:"Partly",wrong:"Wrong"};
  L.slice().reverse().forEach((r,i)=>{ const row=document.createElement("tr"); const mvv=r.claude_dir==="hold"?r.m60:r.claude_mine;
    const cells=[String(L.length-i), r.claude_dir==="buy"?"Buy":r.claude_dir==="sell"?"Sell":"Hold", G[r.grade_call]||"—", pc(mvv), r.claude_dir==="hold"?"":(r.claude_mine>0?"✓":"✗")];
    cells.forEach((c,j)=>{ const td=document.createElement("td"); td.textContent=c; if(j===3) td.className="n "+(mvv>0?"pos":"neg"); row.appendChild(td); }); body.appendChild(row); });
  $("prog").textContent=L.length+" of "+st.index.length+" graded"; }
''')
open(dst, "w", encoding="utf8").write(s); print("ok")
