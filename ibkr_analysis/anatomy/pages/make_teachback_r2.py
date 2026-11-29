import os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(dst), exist_ok=True)
s = open(src, encoding="utf8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:80], s.count(a)); s = s.replace(a, b)


rep("<title>Teach-back Desk</title>", "<title>Teach-back Round 2</title>")
rep("<h1>Teach-back Desk</h1>", "<h1>Teach-back Round 2</h1>")
rep('<div class="lbl">Claude\'s reading, timeframe by timeframe</div>',
    '<div id="plan" class="csum" style="margin:-2px 0 8px;color:var(--mut)"></div>\n        <div class="lbl">Claude\'s reading, timeframe by timeframe</div>')
rep('<div class="lbl">What would you do? (optional)</div>',
    '''<div class="lbl">Grade the holding plan</div>
        <div class="row" id="gHold"><button data-g="right" aria-pressed="false">Right</button><button data-g="partly" aria-pressed="false">Partly</button><button data-g="wrong" aria-pressed="false">Wrong</button><button data-g="na" aria-pressed="false">No trade</button></div>
        <div class="lbl">What would you do? (optional)</div>''')
rep('st.g={call:null,why:null,own:null};\nconst grp=', 'st.g={call:null,why:null,hold:null,own:null};\nconst grp=')
rep('grp("gCall","call","g"); grp("gWhy","why","g"); grp("own","own","o");', 'grp("gCall","call","g"); grp("gWhy","why","g"); grp("gHold","hold","g"); grp("own","own","o");')
rep('st.revealed=false; st.g={call:null,why:null,own:null}; st.h=60;', 'st.revealed=false; st.g={call:null,why:null,hold:null,own:null}; st.h=60;')
rep('document.querySelectorAll("#gCall button,#gWhy button,#own button")', 'document.querySelectorAll("#gCall button,#gWhy button,#gHold button,#own button")')
rep("cc.append(bd,sm);", 'cc.append(bd,sm); $("plan").textContent=C.plan?("Holding plan: "+C.plan):"No trade, so no holding plan.";')
rep("grade_call:st.g.call, grade_why:st.g.why, own:st.g.own,", "grade_call:st.g.call, grade_why:st.g.why, grade_hold:st.g.hold, own:st.g.own, claude_exit_min:C.exit_min, claude_exit_ret:C.exit_ret,")
rep('''if(sgn){ const good=cm>0; head.innerHTML=`<span class="badge ${good?"ok":"bad"}">${good?"Claude: right way":"Claude: wrong way"}</span> <span class="mono">${pc(cm)}</span> <span class="mut">after ${C.h} min</span>`; }''',
    '''if(sgn){ const good=C.exit_ret>0; head.innerHTML=`<span class="badge ${good?"ok":"bad"}">${good?"Claude's exit: gain":"Claude's exit: loss"}</span> <span class="mono">${pc(C.exit_ret)}</span> <span class="mut">out after ${C.exit_min} min (first 1m close across its middle line)</span>`; }''')
rep('const tr=L.filter(r=>r.claude_dir!=="hold"&&Number.isFinite(r.claude_mine)); $("sAvg").textContent=tr.length?Math.round(100*tr.filter(r=>r.claude_mine>0).length/tr.length)+"%":"—";',
    'const tr=L.filter(r=>r.claude_dir!=="hold"&&Number.isFinite(r.claude_exit_ret)); $("sAvg").textContent=tr.length?Math.round(100*tr.filter(r=>r.claude_exit_ret>0).length/tr.length)+"%":"—";')
rep('const mvv=r.claude_dir==="hold"?r.m60:r.claude_mine;', 'const mvv=r.claude_dir==="hold"?r.m60:r.claude_exit_ret;')
rep('r.claude_dir==="hold"?"":(r.claude_mine>0?"✓":"✗")', 'r.claude_dir==="hold"?"":(r.claude_exit_ret>0?"✓":"✗")')
rep('<span>Claude right way (trades)</span>', '<span>Claude exits in profit</span>')
open(dst, "w", encoding="utf8").write(s); print("ok")
