"""Playback Desk = the SPX desk page turned into a minute-by-minute playback: the chart plays forward from a random time, the owner presses Buy
(call) / Sell (put) at the minute he would enter and Exit when he would get out (or lets the chart run with no trade). Saved per chart: every
trade (entry / exit minute, side, price, optional reason), the minutes watched, play / pause log, timeframes looked at, note. Nothing after the
current minute is ever drawn.  py -3.14 -X utf8 make_playback.py spx_desk/index.html playback/index.html"""
import os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(dst), exist_ok=True)
s = open(src, encoding="utf8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:80], s.count(a)); s = s.replace(a, b)


def cut(a, b, new):
    global s
    i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + new + s[j:]


rep("<title>SPX Replay Desk</title>", "<title>Playback Desk</title>")
rep("<h1>SPX Replay Desk</h1>", "<h1>Playback Desk</h1>")
cut('<p class="note">SPY candles stand in', '<button class="jump"',
    '<p class="note">The chart plays forward one minute at a time from a random point of a day you have not seen. Playing to the close is fine: an opportunity can come at any time, and every entry counts as real unless you tag it <b>Practice only</b>. Press <b>Buy</b> (call) or '
    '<b>Sell</b> (put) at the minute you would really enter, and <b>Exit</b> when you would get out. Letting a chart run with no trade is a '
    'real answer too. <b>What matters is the minute you enter.</b> Exit is optional: the bot will not copy exits (it uses its own disciplined exit), so press Exit only if you want to. Pause whenever you like. SPY candles stand in for SPX; up candles red, down green; the date is hidden.</p>\n      ')
cut('<div class="lbl">Your call at', '<div class="card rec"', '''<div class="lbl">Now <span id="nowLbl" class="mono">--:--</span> (SPY <span id="nowPx" class="mono">—</span>) · <span id="posLbl" class="mut">flat</span></div>
        <div class="lbl" id="pnl" aria-live="off"></div>
        <div class="row" style="gap:6px;margin:8px 0;align-items:center">
          <button class="go" id="play" style="flex:1;margin:0">▶ Play</button>
          <button id="step" class="chip">+1 min</button><button id="skip5" class="chip">+5 min</button><button id="skip60" class="chip">+1 h</button>
          <select id="speed" aria-label="Speed"><option value="10000">1 min every 10 s</option><option value="6000">every 6 s</option><option value="4000" selected>every 4 s</option><option value="2500">every 2.5 s</option><option value="1500">every 1.5 s</option><option value="700">every 0.7 s</option><option value="250">every 0.25 s</option></select>
        </div>
        <div class="dir" role="group" aria-label="Trade">
          <button class="b" id="buy">Buy (call)</button>
          <button class="h" id="exit" disabled>Exit (optional)</button>
          <button class="s" id="sell">Sell (put)</button>
        </div>
        <button id="prac" class="chip" aria-pressed="false" disabled style="margin:6px 0">Practice only: I would not take this one for real (P)</button>
        <div class="lbl">Why (optional, tap before Buy / Sell / Exit)</div>
        <div class="row" id="rsn"></div>
        <div class="lbl">Note (optional)</div>
        <textarea id="note" placeholder="e.g. waited for a solid 1m candle off yesterday's low; out when 1m lost the middle line"></textarea>
        <button class="go" id="lock">Finish this chart</button>
        <div id="res" class="res" hidden></div>
        <button id="next" class="go" hidden>Next chart</button>
        <div id="why" hidden></div><div id="tfread" hidden></div><div id="tfact" hidden></div>
        <p class="note">Keys: Space = play / pause, → = +1 min, B = buy, S = sell, E = exit, P = practice. Skipped minutes (+5 min / +1 h) are noted as skipped, not as watched.</p>
      </div>
      ''')
rep('<div class="stats"><div class="stat"><b id="sN">0</b><span>decisions</span></div><div class="stat"><b id="sHit">—</b><span>right way (buy / sell)</span></div><div class="stat"><b id="sAvg">—</b><span>avg move your way</span></div></div>',
    '<div class="stats"><div class="stat"><b id="sN">0</b><span>charts</span></div><div class="stat"><b id="sHit">—</b><span>trades</span></div><div class="stat"><b id="sAvg">—</b><span>avg SPY move a trade</span></div></div>')
rep('<th>#</th><th>Call</th><th>Hold</th><th>Move</th><th></th>', '<th>#</th><th>Trades</th><th>Held</th><th>SPY move</th><th></th>')
rep("Your decisions will list here as you make them.</td></tr></tbody>", "Your charts will list here.</td></tr></tbody>")
rep('<div class="lbl">Your record</div>', '<div class="lbl">Your charts</div>')
# ---- JS
cut("function barsFor(tf, withNext){", "function draw(){", '''function barsFor(tf){ const M=st.mom; const m1=toBars(M.m1).concat(toBars(M.next).slice(0,st.cur));
  if(tf===1) return m1; if(tf===5) return agg(m1,5,null);
  const today=m1.filter(b=>b.d===0); const prior=toBars(tf===15?M.m15:tf===60?M.m60:tf===240?M.h4:M.dy).filter(b=>b.d<0);
  return prior.concat(agg(today, tf, null)); }
function tradeMarks(T,B){ const w=st.tf, out=[]; const at=m=>{ for(let i=B.length-1;i>=0;i--){ const b=B[i]; if(b.d===0 && b.m<=m-1 && m-1<b.m+w) return i; if(b.d<0) break; } return -1; };
  [...st.trades, ...(st.open?[st.open]:[])].forEach(x=>{ const i=at(x.m); if(i>=0) out.push({time:T[i], position:x.side>0?"belowBar":"aboveBar", color:x.side>0?"#38bdf8":"#c084fc", shape:x.side>0?"arrowUp":"arrowDown", text:x.side>0?"BUY":"SELL"});
    if(x.exit_m!=null){ const j=at(x.exit_m); if(j>=0) out.push({time:T[j], position:"inBar", color:"#f0a33a", shape:"square", text:"X"}); } }); return out; }
''')
rep('S.candle.setMarkers([{time:T[mi], position:"aboveBar", color:"#f0a33a", shape:"arrowDown", text:st.revealed?"you decided here":"now"}]);',
    'S.candle.setMarkers(tradeMarks(T,B).concat([{time:T[mi], position:"aboveBar", color:"#8b97a6", shape:"arrowDown", text:"now"}]).sort((a,b)=>a.time-b.time)); if(st.pl){ try{ S.candle.removePriceLine(st.pl); }catch(e){} st.pl=null; } if(st.open) st.pl=S.candle.createPriceLine({price:st.open.px, color:st.open.side>0?"#38bdf8":"#c084fc", lineWidth:1, lineStyle:2, axisLabelVisible:true, title:(st.open.side>0?"CALL ":"PUT ")+fm(st.open.m)});')
rep("st.revealed=false; st.dir=null;", "st.revealed=false; st.dir=null; st.cur=0; st.trades=[]; st.open=null; st.done=false; st.log=[]; st.playMs=0; stopPlay();")
rep('$("lock").disabled=true; $("lock").hidden=false;', '$("lock").disabled=false; $("lock").hidden=false; $("exit").disabled=true; $("posLbl").textContent="flat"; pnlUpd();')
rep('$("ctx").textContent="Moment "+st.mom.id.slice(1)', '$("ctx").textContent="Chart "+(+st.mom.id.slice(1)+1)')
rep("if(!st.revealed && st.mom && st.saved[st.mom.id]) loadMoment();", "if(!st.done && st.mom && st.saved[st.mom.id]) loadMoment();")
cut('$("lock").onclick=async()=>{', '$("next").onclick=', r'''const RSN=["Reversal off a stretch","Pullback in trend","Broke a level","Held a level","Solid confirming candle","Middle line reclaim / loss","1h candle flip","Momentum","Stop / wrong","Target / enough","Other (see note)"];
let rsnSel=null;
function rsnBuild(){ const box=$("rsn"); box.innerHTML=""; RSN.forEach(r=>{ const b=document.createElement("button"); b.className="chip"; b.textContent=r; b.setAttribute("aria-pressed","false");
  b.onclick=()=>{ rsnSel=rsnSel===r?null:r; box.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x.textContent===rsnSel))); }; box.appendChild(b); }); }
function rsnClear(){ rsnSel=null; $("rsn").querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed","false")); }
const fm=m=>String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0");
function nowMin(){ return st.mom.t+st.cur; }
function lastPx(){ return st.cur>0? st.mom.next.c[st.cur-1] : st.mom.m1.c[st.mom.m1.c.length-1]; }
const DK="pb_draft_v1";
function draftSave(){ try{ if(!st.mom||st.done) return; localStorage.setItem(DK, JSON.stringify({mid:st.mom.id, cur:st.cur, trades:st.trades, open:st.open, log:st.log, playMs:st.playMs, t0:st.t0, note:$("note").value, tfs:[...st.tfSeen]})); }catch(e){} }
function draftClear(){ try{ localStorage.removeItem(DK); }catch(e){} }
function draftRestore(){ try{ const d=JSON.parse(localStorage.getItem(DK)||"null"); if(!d||!st.mom||d.mid!==st.mom.id) return false; st.cur=Math.min(d.cur||0, st.mom.next.m.length); st.trades=d.trades||[]; st.open=d.open||null;
  st.log=(d.log||[]).concat([["restored", st.mom.t+st.cur]]); st.playMs=d.playMs||0; st.t0=d.t0||st.t0; $("note").value=d.note||""; (d.tfs||[]).forEach(x=>st.tfSeen.add(x)); $("exit").disabled=!st.open; $("prac").disabled=!st.open; $("prac").setAttribute("aria-pressed",String(!!(st.open&&st.open.practice))); return true; }catch(e){ return false; } }
function pnlUpd(){ const el=$("pnl"); if(!el||!st.mom) return; const px=lastPx(), o=st.open; const op=o?o.side*(px/o.px-1)*100:0;
  const cl=st.trades.reduce((s,x)=>s+x.move,0); const today=new Date().toDateString();
  const td=Object.values(st.saved||{}).filter(r=>r.mid!==st.mom.id && new Date(r.at).toDateString()===today).flatMap(r=>r.trades||[]).reduce((s,x)=>s+x.move,0);
  el.innerHTML=""; const add=(t,v,extra)=>{ const a=document.createElement("span"); a.textContent=t; const b=document.createElement("b"); b.className="mono "+(v>0?"pos":v<0?"neg":"");
    b.textContent=pc(v)+(extra||""); el.append(a,b); };
  if(o) add("Open trade: ",op," ("+(o.side*(px-o.px)>=0?"+":"−")+"$"+Math.abs(o.side*(px-o.px)).toFixed(2)+" a SPY share)  · "); else { const a=document.createElement("span"); a.textContent="No open trade  · "; el.append(a); }
  add("  This chart: ",cl+op,"  · "); add("  Today: ",td+cl+op,""); }
function updNow(){ pnlUpd(); $("nowLbl").textContent=fm(nowMin())+" New York, "+st.mom.dow; $("nowPx").textContent="$"+lastPx().toFixed(2);
  $("posLbl").textContent=st.open?(st.open.side>0?"in a CALL since ":"in a PUT since ")+fm(st.open.m)+" (SPY "+pc(st.open.side*(lastPx()/st.open.px-1)*100)+" your way)"+(st.open.practice?" · practice":""):"flat"; }
function stopPlay(){ if(st.timer){ clearInterval(st.timer); st.timer=null; st.playMs+=Date.now()-st.playT; } const p=$("play"); if(p) p.textContent="▶ Play"; }
function stepOne(){ if(st.done) return false; if(st.cur>=st.mom.next.m.length){ stopPlay(); finish(true); return false; } st.cur++; draw(); updNow(); draftSave(); return true; }
function startPlay(){ if(st.done||st.timer) return; st.playT=Date.now(); st.timer=setInterval(()=>{ if(!stepOne()) stopPlay(); }, +$("speed").value); $("play").textContent="❚❚ Pause"; }
$("play").onclick=()=>{ if(st.timer) stopPlay(); else startPlay(); st.log.push([st.timer?"play":"pause", nowMin()]); };
$("step").onclick=()=>{ stopPlay(); stepOne(); };
function skip(n){ if(st.done) return; stopPlay(); const from=nowMin(); const k=Math.min(n, st.mom.next.m.length-st.cur); st.cur+=k; st.log.push(["skip", from, k]); draw(); updNow(); draftSave();
  if(st.cur>=st.mom.next.m.length) finish(true); }
$("skip5").onclick=()=>skip(5); $("skip60").onclick=()=>skip(60);
$("speed").onchange=()=>{ st.log.push(["speed:"+$("speed").value, nowMin()]); if(st.timer){ stopPlay(); startPlay(); } };
function enter(side){ if(st.done) return; if(st.open) exitT(false, "new entry"); st.open={side, m:nowMin(), px:lastPx(), why_in:rsnSel, tf_in:st.tf, playing:!!st.timer}; rsnClear(); $("exit").disabled=false; $("prac").disabled=false; $("prac").setAttribute("aria-pressed","false"); draw(); updNow(); draftSave(); }
function exitT(auto, why){ if(!st.open) return; const o=st.open; st.trades.push({...o, exit_m:nowMin(), exit_px:lastPx(), why_out:why||(auto?"chart end":rsnSel), pressed_exit:!auto&&!why, tf_out:st.tf, move:o.side*(lastPx()/o.px-1)*100, auto:!!auto});
  st.open=null; rsnClear(); $("exit").disabled=true; $("prac").disabled=true; $("prac").setAttribute("aria-pressed","false"); draw(); updNow(); draftSave(); }
function prac(){ if(!st.open||st.done) return; st.open.practice=!st.open.practice; $("prac").setAttribute("aria-pressed",String(!!st.open.practice)); updNow(); draftSave(); }
$("prac").onclick=prac;
$("buy").onclick=()=>enter(1); $("sell").onclick=()=>enter(-1); $("exit").onclick=()=>exitT(false);
document.addEventListener("keydown",e=>{ const tg=e.target&&e.target.tagName; if(tg==="TEXTAREA"||tg==="INPUT"||tg==="SELECT") return; const k=e.key.toLowerCase();
  if(k===" "){ e.preventDefault(); $("play").click(); } else if(k==="arrowright"){ e.preventDefault(); $("step").click(); } else if(k==="b") enter(1); else if(k==="s") enter(-1); else if(k==="e") exitT(false); else if(k==="p") prac(); });
async function finish(auto){ if(st.done) return; stopPlay(); if(st.open) exitT(true); st.done=true; draftClear();
  const rec={mid:st.mom.id, t0:st.mom.t, end_m:nowMin(), watched:st.cur, trades:st.trades, note:$("note").value.slice(0,1000), secs:Math.round((Date.now()-st.t0)/1000),
    play_secs:Math.round(st.playMs/1000), speed:+$("speed").value, tfs:[...st.tfSeen], log:st.log.slice(0,300), ended:auto?"close":"finish", dow:st.mom.dow, at:new Date().toISOString()};
  const res=$("res"); res.hidden=false; res.innerHTML=""; const h=document.createElement("div");
  h.textContent=st.trades.length?("Saved: "+st.trades.length+" trade"+(st.trades.length>1?"s":"")+"."):"Saved: no trade on this chart (that counts too)."; res.appendChild(h);
  if(st.trades.length){ const tb=document.createElement("table"); st.trades.forEach(x=>{ const tr=document.createElement("tr"); const a=document.createElement("td");
    a.textContent=(x.side>0?"Call ":"Put ")+fm(x.m)+" → "+fm(x.exit_m)+" ("+(x.exit_m-x.m)+" min)"+(x.auto?" · closed at chart end":"")+(x.practice?" · practice":""); const b=document.createElement("td");
    b.className="n "+(x.move>0?"pos":x.move<0?"neg":""); b.textContent=pc(x.move)+" SPY"; tr.append(a,b); tb.appendChild(tr); }); res.appendChild(tb); }
  $("lock").hidden=true; $("next").hidden=false; $("exit").disabled=true;
  if(st.col){ try{ await st.col.doc(st.mom.id).set(rec); }catch(e){ $("saveBanner").hidden=false; $("saveBanner").textContent="This chart could not be saved ("+(e&&e.code||"error")+"). Keep going; later ones may save."; } }
  else { st.saved[st.mom.id]=rec; renderRec(); } }
$("lock").onclick=()=>finish(false);
rsnBuild();
''')
cut("function renderRec(){", "// ---------- start ----------", r'''function renderRec(){ const L=Object.values(st.saved).sort((a,b)=>String(a.at).localeCompare(String(b.at))); $("sN").textContent=L.length;
  const T=L.flatMap(r=>r.trades||[]); $("sHit").textContent=T.length; $("sAvg").textContent=T.length?pc(T.reduce((s,x)=>s+x.move,0)/T.length):"—";
  const body=$("recBody"); body.innerHTML="";
  if(!L.length){ const r=document.createElement("tr"); const td=document.createElement("td"); td.colSpan=5; td.className="mut"; td.textContent="Your charts will list here."; r.appendChild(td); body.appendChild(r); }
  else L.slice().reverse().forEach((r,i)=>{ const row=document.createElement("tr"); const tr=r.trades||[]; const mv=tr.reduce((s,x)=>s+x.move,0);
    [String(L.length-i), tr.length?tr.map(x=>x.side>0?"Call":"Put").join(", "):"none", tr.length?tr.map(x=>(x.exit_m-x.m)+"m").join(", "):"", tr.length?pc(mv):"", ""].forEach((c,j)=>{
      const td=document.createElement("td"); td.textContent=c; if(j===3&&tr.length) td.className="n "+(mv>0?"pos":"neg"); row.appendChild(td); }); body.appendChild(row); });
  const today=new Date().toDateString(); const nToday=L.filter(r=>new Date(r.at).toDateString()===today).length;
  $("prog").textContent=L.length+" of "+st.index.length+" done · today "+nToday+" of 40"; }
''')
rep('" done"; draw(); }' + chr(10) + 'function moves()', '" done"; if(draftRestore()) updNow(); draw(); }' + chr(10) + 'function moves()')
open(dst, "w", encoding="utf8").write(s); print("ok", len(s))
