"""Independent exact audit of the measured pipeline and the recorded interventions."""
from native_trace import W, HERE, require, sha, keep, input_data
from fractions import Fraction as F
from pathlib import Path
from math import factorial, nextafter, inf
import struct,json
def word(h):
    require(len(h)==16 and bytes.fromhex(h).hex()==h,'binary64 hex expected')
    return struct.unpack('>d',bytes.fromhex(h))[0]
def exact(h):return F(word(h))
def encode(x):return struct.pack('>d',float(x)).hex()
def middle(a,b):return (F(a)+F(b))/2
def inside(v,lo,hi):
    return middle(nextafter(v,-inf),v)<lo<=hi<middle(v,nextafter(v,inf))

def enclosure(x,kind,n=80):
    # Taylor through power 80 about zero. Every real derivative has
    # absolute value <= 1. Work on the supplied binary argument exactly.
    require(kind in ['sine','cosine'] and abs(x)<7,'unexpected argument')
    first=int(kind=='sine')
    val=F(0)
    for j in reversed(range(first,n+1,2)):
        val=val*x*x+F((-1)**((j-first)//2),factorial(j))
    if first:val*=x
    err=abs(x)**(n+1)/factorial(n+1)
    return val-err,val+err
def rounded(values,swaps):
    # Reconstruct all downstream operations one binary64 rounding at a time.
    c,p,q=[values[i:i+3] for i in [5,8,11]]
    product=lambda a,b:encode(exact(a)*exact(b))
    plus=lambda a,b:encode(exact(a)+exact(b))
    x=[product(a,swaps[1]) for a in p]
    m=[plus(a,b) for a,b in zip(c,x)]
    y=[product(a,swaps[0]) for a in q]
    z=[plus(a,b) for a,b in zip(m,y)]
    return x+m+y+z,z+[encode(exact(z[0])/2)]

def compare(log,reference):
    require(log['law']==reference['law'],'wrong angle')
    a,b=log['wasm'],reference['values']
    require(len(a)==len(b)==26 and a[0:3]==b[0:3] and a[5:14]==b[5:14],'different inputs')
    require(float(log['law'][5:])==word(a[0]),'parsed angle')
    require(a[2]==encode(exact(a[0])*exact(a[1])),'unexpected conversion')
    require([word(x) for x in a[5:14]]==[3.25,1,0.5,-1.25,1,0.5,0,-0.75,1.5],'basis')
    for vec,output in [(a,log['output']),(b,reference['end'])]:
        rest,end=rounded(vec,vec[3:5])
        # The only allowed loss here is a zero sign on an exact product.
        require([exact(h) for h in rest]==[exact(h) for h in vec[14:]],'stage replay')
        require(end==output,'final observation')
    diff=[j for j,(u,v) in enumerate(zip(a,b)) if u!=v]
    trig=[j for j in (3,4) if j in diff]
    seen=[i for i,(u,v) in enumerate(zip(log['output'],reference['end'])) if u!=v]
    require(diff==log['changed'] and seen==log['visible'],'record comparison')
    require([['sine','cosine'][t-3] for t in trig]==log['first'],'first comparison')
    if not trig:
        require(not diff and not seen and log['swaps'] is None,'missing case')
        return None
    require(len(trig)==1,'review simultaneous split')
    t=trig[0]
    require(log['swaps'][t-3]==log['swaps'][2]==reference['end'],'sufficiency')
    require(log['swaps'][4-t]==log['output'],'other slot control')
    for i,s in enumerate([[b[3],a[4]],[a[3],b[4]],b[3:5]]):
        require(rounded(a,s)[1]==log['swaps'][i],'intervention replay')
    u,v=word(a[t]),word(b[t])
    require(nextafter(u,v)==v and u!=v,'nonadjacent')
    l,r=enclosure(exact(a[2]),log['first'][0])
    winners=[s for s,x in [('room',u),('native',v)] if inside(x,l,r)]
    require(len(winners)==1,'insufficient enclosure')
    # Save a much shorter outward-rounded rational enclosure for display.
    scale=10**38
    low=l*scale//1;high=-((-r)*scale//1)
    require(inside(u if winners[0]=='room' else v,F(low,scale),F(high,scale)),'display enclosure')
    return dict(law=log['law'],first=log['first'][0],nearest=winners[0],low=str(low),high=str(high),digits=38,
        midpoint=str(middle(u,v)),signedGap=str(F(u)-F(v)),visible=seen,last=max(diff))
def audit():
    native=json.loads((W/'native-stages.json').read_bytes())
    captured=json.loads((W/'measured.json').read_bytes())
    baseline,previous,_=input_data()
    require(len(captured)==362 and len(native['rows'])==365,'length')
    controls={r['law']:r for r in native['rows']}
    require(len(controls)==365,'labels')
    out=[]
    for log,r in zip(captured,baseline[3:],strict=True):
        require(r['label']==log['law'] and log['output']==r['input']+[r['output']],'original mismatch')
        pick=compare(log,controls[log['law']])
        if pick:out.append(pick)
    require([r['law'] for r in out if r['visible']]==[r['law'] for r in previous['differences']],'publication mismatch')
    require(len(out)==21,'count')
    return out
if __name__=='__main__':
    from collections import Counter
    rows=audit()
    print('PASS 362 turn calculations, conversion, four vector stages, previous output words and 63 substitutions')
    print('First result, visible, nearer',Counter((r['first'],bool(r['visible']),r['nearest']) for r in rows))
    for r in rows:print(r['law'],r['first'],r['nearest'],r['visible'],r['last'])
    keep(W/'bounds.json',(json.dumps(rows,separators=(',',':'))+'\n').encode())
