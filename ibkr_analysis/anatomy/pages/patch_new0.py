import sys,re
p, mode = sys.argv[1], sys.argv[2]
s = open(p, encoding="utf8").read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (a[:60], c)
    s = s.replace(a, b)
# labels with live values
rep('<div class="lbl" id="lRsi">RSI(6) · 25 / 80</div>', '<div class="lbl" id="lRsi">RSI(6) · 25 / 80<span class="rv" id="vRsi"></span></div>')
rep('<div class="lbl" id="lNew0">NEW0 中线 · 20 / 80</div>', '<div class="lbl" id="lNew0">NEW0 · 20 / 80<span class="rv" id="vNew0"></span></div>')
rep('</style>', '.rv{text-transform:none;letter-spacing:0;margin-left:10px;color:var(--fg)} .rv b{font-weight:500;margin-right:8px} .rv .on{background:#2a3340;border-radius:4px;padding:0 4px}\n</style>')
# series: FILLRGN(中线,20,中线<20,#AD0FAD) as a histogram based at 20, then 短线 blue, 中线 yellow, 长线 purple
old = 'S.new0=ln(C.new0,"#f0a33a",1.5)'
new = 'S.nf=C.new0.addHistogramSeries({base:20,color:"rgba(173,15,173,.6)",lastValueVisible:false,priceLineVisible:false});S.n0s=ln(C.new0,"#4c8dff");S.new0=ln(C.new0,"#f0c419",1.5);S.n0l=ln(C.new0,"#b06be0")'
rep(old, new)
# maths: 短线 = SMA(SMA(RSV8,3,1),3,1), 长线 = SMA(RSV55,5,1)
rsv = 'const rsv=n=>{const L=roll(l,n,a=>Math.min(...a)),H=roll(h,n,a=>Math.max(...a));return c.map((v,i)=>(v-L[i])/(H[i]-L[i])*100);};const new0s=smaCN(smaCN(rsv(8),3),3),new0l=smaCN(rsv(55),5);\n  '
if mode == "desk":
    rep('  return {ma20, up:', '  ' + rsv + 'return {new0s, new0l, ma20, up:')
else:
    rep('  return {ma20,up:', '  ' + rsv + 'return {new0s,new0l,ma20,up:')
# drawing
nd = ('S.n0s.setData(line(I.new0s,true));S.n0l.setData(line(I.new0l,true));'
      'S.nf.setData(I.new0.map((v,i)=>Number.isFinite(v)&&v<20?{time:T[i],value:v}:{time:T[i]}));'
      'S.new0.setMarkers(n0marks(I,T));')
if mode == "desk":
    rep('  S.new0.setData(line(I.new0,true));', '  S.new0.setData(line(I.new0,true));' + nd)
    rep('if(!st.revealed) mi=T.length-1;\n', 'if(!st.revealed) mi=T.length-1;\n  st.lastI=I; st.lastT=T; st.legI=mi; legNow();\n')
    anchor = 'function vis(){'
else:
    rep('  S.new0.setData(line(I.new0,true));', '  S.new0.setData(line(I.new0,true));' + nd)
    rep('  lastLen=n;}', '  st.lastI=I;st.lastT=T;st.legI=n-1;legNow();\n  lastLen=n;}')
    anchor = 'function vis(){'
helpers = r'''// NEW0 signals (owner's formula): 看底 中线<20, 看顶 中线>80, 黄金坑 短线<15 AND 中线<15 AND 长线<15; marked where each run starts
function n0marks(I,T){const mk=[];let pb=0,pt=0,pg=0;for(let i=0;i<T.length;i++){const z=I.new0[i],s5=I.new0s[i],l5=I.new0l[i];
  const b=z<20,t=z>80,g=s5<15&&z<15&&l5<15;
  if(t&&!pt) mk.push({time:T[i],position:"aboveBar",color:"#e5484d",shape:"arrowDown",text:"看顶"});
  if(g&&!pg) mk.push({time:T[i],position:"belowBar",color:"#f0c419",shape:"arrowUp",text:"黄金坑"});
  else if(b&&!pb) mk.push({time:T[i],position:"belowBar",color:"#30a46c",shape:"arrowUp",text:"看底"});
  pb=b;pt=t;pg=g;}return mk;}
// live numbers above RSI and NEW0: the bar under the cursor, else the latest bar
function leg(i){const I=st.lastI;if(!I||i==null||i<0||i>=I.rsi.length)return;const f=v=>Number.isFinite(v)?v.toFixed(2):"-";
  const r=I.rsi[i],z=I.new0[i],s5=I.new0s[i],l5=I.new0l[i];const flag=(name,on,col)=>'<b class="'+(on?"on":"")+'" style="color:'+(on?col:"var(--mut)")+'">'+name+" "+(on?1:0)+"</b>";
  $("vRsi").innerHTML='<b style="color:'+(r>80?"#e5484d":r<25?"#30a46c":"var(--fg)")+'">RSI6 '+f(r)+"</b>";
  $("vNew0").innerHTML='<b style="color:#4c8dff">短线 '+f(s5)+'</b><b style="color:#f0c419">中线 '+f(z)+'</b><b style="color:#b06be0">长线 '+f(l5)+"</b>"
    +flag("看底",z<20,"#30a46c")+flag("黄金坑",s5<15&&z<15&&l5<15,"#f0c419")+flag("看顶",z>80,"#e5484d");}
function legNow(){const T=st.lastT;const hi=(st.hoverT!=null&&T)?T.indexOf(st.hoverT):-1;leg(hi>=0?hi:st.legI);}
Object.values(C).forEach(ch=>ch.subscribeCrosshairMove(p=>{st.hoverT=(p&&p.time!=null)?p.time:null;legNow();}));
'''
rep(anchor, helpers + anchor)
open(p, "w", encoding="utf8").write(s)
print("ok", p)
