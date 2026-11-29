import os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(dst), exist_ok=True)
s = open(src, encoding="utf8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:80], s.count(a)); s = s.replace(a, b)


rep("<title>SPY Replay Desk</title>", "<title>SPX Replay Desk</title>")
rep("<h1>SPY Replay Desk</h1>", "<h1>SPX Replay Desk</h1>")
rep('<p class="note">Real SPY prices;', '<p class="note">SPY candles stand in for SPX (same % moves); 50 fresh moments, each call is priced later on real SPX same-day options;')
rep('''<button data-h="5" aria-pressed="false">5 min</button><button data-h="15" aria-pressed="true">15 min</button>
          <button data-h="30" aria-pressed="false">30 min</button><button data-h="60" aria-pressed="false">60 min</button>''',
    '''<button data-h="30" aria-pressed="false">30 min</button><button data-h="60" aria-pressed="true">60 min</button>''')
rep("dir:null, h:15, c:2,", "dir:null, h:60, c:2,")
rep('''const v1=st.momIdx.v1===1?"V1 rule fired here: <b>call</b> (15-min close below the band, RSI 6 &lt; 25, NEW0 &lt; 20)":st.momIdx.v1===-1?"V1 rule fired here: <b>put</b> (15-min close above the band, RSI 6 &gt; 80, NEW0 &gt; 80)":"V1 rule did not fire at this moment.";''',
    'const v1="Your call will be priced on the real SPX same-day option after all 50 are done.";')
open(dst, "w", encoding="utf8").write(s); print("ok")
