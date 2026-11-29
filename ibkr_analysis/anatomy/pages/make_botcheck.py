"""Bot Check page = the SPX desk page with the ticket replaced: the frozen bot v3's call + reasons + wait flags; the owner taps Agree or his
call + one reason. No outcome is ever shown. py -3.14 -X utf8 make_botcheck.py spx_desk/index.html botcheck/index.html"""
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


rep("<title>SPX Replay Desk</title>", "<title>Bot Check</title>")
rep("<h1>SPX Replay Desk</h1>", "<h1>Bot Check</h1>")
cut('<p class="note">SPY candles stand in', '<button class="jump"',
    '<p class="note">Fresh moments you have not seen. The bot (frozen v3) has made its call; check it. Tap <b>Agree</b> if you would do the same, '
    'or tap your own call and the main reason. What happened next is shown only after you save, and a saved answer cannot be changed.SPY candles stand in for SPX; up candles red, down green. '
    'The date is hidden; 4h and D show today\'s candle so far.</p>\n      ')
cut('<div class="lbl">Your call at', '<div class="card rec"',
    '''<div class="lbl">Bot's call at <span id="nowLbl" class="mono">--:--</span> (SPY <span id="nowPx" class="mono">—</span>)</div>
        <div id="botBox" class="res" style="margin-top:4px"></div>
        <button class="go" id="agree">Agree with the bot</button>
        <div class="lbl" style="margin-top:12px">Or your call</div>
        <div class="dir" role="group" aria-label="Your call">
          <button class="b" data-dir="buy" aria-pressed="false">Buy</button>
          <button class="h" data-dir="hold" aria-pressed="false">Hold</button>
          <button class="s" data-dir="sell" aria-pressed="false">Sell</button>
        </div>
        <div class="lbl">Main reason the bot is wrong (optional)</div>
        <div class="row" id="rsn"></div>
        <div class="lbl">Note (optional)</div>
        <textarea id="note" placeholder="e.g. 1h turning from a high, wait for a solid 1m candle"></textarea>
        <button class="go" id="lock" disabled>Save my correction</button>
        <div id="res" class="res" hidden></div>
        <button id="next" class="go" hidden>Next chart</button>
        <div id="why" hidden></div><div id="tfread" hidden></div><div id="tfact" hidden></div>
      </div>
      ''')
rep('<div class="stats"><div class="stat"><b id="sN">0</b><span>decisions</span></div><div class="stat"><b id="sHit">—</b><span>right way (buy / sell)</span></div><div class="stat"><b id="sAvg">—</b><span>avg move your way</span></div></div>',
    '<div class="stats"><div class="stat"><b id="sN">0</b><span>checked</span></div><div class="stat"><b id="sHit">—</b><span>agreed</span></div><div class="stat"><b id="sAvg">—</b><span>corrected</span></div></div>')
rep('<th>#</th><th>Call</th><th>Hold</th><th>Move</th><th></th>', '<th>#</th><th>Bot</th><th>You</th><th>Reason</th><th></th>')
rep("Your decisions will list here as you make them.</td></tr></tbody>", "Your checks will list here.</td></tr></tbody>")
rep('<div class="lbl">Your record</div>', '<div class="lbl">Your checks</div>')
# ---- JS: bot box, reasons, save handlers (no reveal), record
rep('''  $("res").hidden=true; $("next").hidden=true;''', '''  $("res").hidden=true; $("next").hidden=true; $("agree").hidden=false; st.done=false; st.rsn=null; rsnReset(); renderBot(); $("lock").textContent="Save"; $("lock").hidden=false;''')
cut('$("lock").onclick=async()=>{', '$("next").onclick=', r'''const RSN=["Unclear / mixed","No confirming candle yet","Level in the way","Chasing a stretch","Gap day","Against the short frames","Higher timeframe says otherwise","Bot misread the candles","Other (see note)"];
function rsnBuild(){ const box=$("rsn"); box.innerHTML=""; RSN.forEach(r=>{ const b=document.createElement("button"); b.className="chip"; b.textContent=r; b.setAttribute("aria-pressed","false");
  b.onclick=()=>{ if(st.done) return; st.rsn=st.rsn===r?null:r; box.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed", String(x.textContent===st.rsn))); okLock(); }; box.appendChild(b); }); }
function rsnReset(){ $("rsn").querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed","false")); }
function okLock(){ if(st.done) return; const dis=!!st.dir && st.dir!==st.mom.bot.call; $("lock").disabled=!st.dir; $("agree").hidden=dis;
  $("lock").textContent=dis?"Disagree with the bot: save my call":"Save"; }
document.querySelectorAll("[data-dir]").forEach(b=>b.addEventListener("click",okLock));
const CALLW={buy:"BUY",hold:"HOLD (wait)",sell:"SELL"};
function renderBot(){ const B=st.mom.bot, box=$("botBox"); box.innerHTML=""; const h=document.createElement("div");
  const bd=document.createElement("span"); bd.className="badge"; bd.style.color=B.call==="buy"?"var(--buy)":B.call==="sell"?"var(--sell)":"var(--hold)"; bd.textContent=CALLW[B.call];
  const cf=document.createElement("span"); cf.className="mut"; cf.textContent="  confidence "+Math.round(B.conf*100)+"%"; h.append(bd,cf); box.appendChild(h);
  const add=(title,items)=>{ if(!items.length) return; const l=document.createElement("div"); l.className="lbl"; l.textContent=title; box.appendChild(l); const ul=document.createElement("ul"); ul.style.margin="2px 0 4px 18px"; ul.style.padding="0";
    items.forEach(t=>{ const li=document.createElement("li"); li.textContent=t; ul.appendChild(li); }); box.appendChild(ul); };
  add("Why", B.why); add("It might wait instead, because", B.wait); }
async function save(rec){ st.done=true; $("lock").hidden=true; $("agree").hidden=true; $("next").hidden=false;
  const res=$("res"); res.hidden=false; res.textContent=rec.agree?"Saved: you agree with the bot.":"Saved: you disagree with the bot. Your call "+CALLW[rec.dir]+(rec.reason?" · "+rec.reason:"")+".";
  if(st.col){ try{ await st.col.doc(st.mom.id).set(rec); }catch(e){ $("saveBanner").hidden=false; $("saveBanner").textContent="This check could not be saved ("+(e&&e.code||"error")+"). Keep going; later ones may save."; } }
  else { st.saved[st.mom.id]=rec; renderRec(); }
  reveal(rec); }
// After saving (the saved answer is locked): show what SPY did next, and whether the bot's call and his call went the right way.
function reveal(rec){ st.revealed=true; st.tf=1; document.querySelectorAll("[data-tf]").forEach(x=>x.setAttribute("aria-pressed",x.dataset.tf==="1")); draw();
  const mv=moves(), res=$("res"); const sg=c=>c==="buy"?1:c==="sell"?-1:0;
  const line=(who,c)=>{ const p=document.createElement("div"); const s=sg(c); const v=s?s*mv.m60:null;
    p.textContent=who+": "+CALLW[c]+(s?(v>0?"  -  right way, "+pc(v)+" after 60 min":"  -  wrong way, "+pc(v)+" after 60 min"):"  -  no trade"); return p; };
  res.appendChild(line("Bot", rec.bot_call)); if(!rec.agree) res.appendChild(line("You", rec.dir));
  const tb=document.createElement("table"); [["SPY after 5 min",mv.m5],["after 15 min",mv.m15],["after 30 min",mv.m30],["after 60 min",mv.m60]].forEach(([k,v])=>{
    const tr=document.createElement("tr"); const a=document.createElement("td"); a.textContent=k; const b=document.createElement("td"); b.className="n "+(v>0?"pos":v<0?"neg":""); b.textContent=pc(v); tr.append(a,b); tb.appendChild(tr); });
  res.appendChild(tb); const n=document.createElement("p"); n.className="note"; n.textContent="Your saved answer is locked; the dim candles on the 1m chart are what came next."; res.appendChild(n); }
const base=()=>({mid:st.mom.id, bot_call:st.mom.bot.call, bot_conf:st.mom.bot.conf, bot_wait:st.mom.bot.wait, note:$("note").value.slice(0,1000),
  secs:Math.round((Date.now()-st.t0)/1000), tfs:[...st.tfSeen], t:st.mom.t, dow:st.mom.dow, at:new Date().toISOString()});
$("agree").onclick=()=>{ if(st.done) return; save({...base(), agree:true, dir:st.mom.bot.call, reason:null}); };
$("lock").onclick=()=>{ if(st.done||!st.dir) return; save({...base(), agree:st.dir===st.mom.bot.call, dir:st.dir, reason:st.rsn}); };
rsnBuild();
''')
cut("function renderRec(){", "// ---------- start ----------", r'''function renderRec(){ const L=Object.values(st.saved).sort((a,b)=>String(a.at).localeCompare(String(b.at))); $("sN").textContent=L.length;
  const ag=L.filter(r=>r.agree).length; $("sHit").textContent=L.length?ag:"—"; $("sAvg").textContent=L.length?L.length-ag:"—"; const body=$("recBody"); body.innerHTML="";
  if(!L.length){ const r=document.createElement("tr"); const td=document.createElement("td"); td.colSpan=5; td.className="mut"; td.textContent="Your checks will list here."; r.appendChild(td); body.appendChild(r); return; }
  const W={buy:"Buy",hold:"Hold",sell:"Sell"};
  L.slice().reverse().forEach((r,i)=>{ const row=document.createElement("tr"); [String(L.length-i), W[r.bot_call]||"", W[r.dir]||"", r.agree?"":(r.reason||""), r.agree?"Agree":"Disagree"].forEach(c=>{ const td=document.createElement("td"); td.textContent=c; row.appendChild(td); }); body.appendChild(row); });
  $("prog").textContent=L.length+" of "+st.index.length+" done"; }
''')
rep('$("ctx").textContent="Moment "+st.mom.id.slice(1)', '$("ctx").textContent="Chart "+(+st.mom.id.slice(1)+1)')
open(dst, "w", encoding="utf8").write(s); print("ok", len(s))
