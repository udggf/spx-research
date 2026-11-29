import sys
p=sys.argv[1]; s=open(p,encoding="utf8").read()
a='S.n0l=ln(C.new0,"#b06be0")'
assert s.count(a)==1
s=s.replace(a, a+';[S.nf,S.n0s,S.new0,S.n0l].forEach(x=>x.applyOptions({autoscaleInfoProvider:()=>({priceRange:{minValue:0,maxValue:100},margins:{above:18,below:18}})}))')
a='.rv{text-transform:none'
assert s.count(a)==1
s=s.replace(a, '#cNew0{height:130px!important} '+a)
open(p,"w",encoding="utf8").write(s); print("ok")
