"""Ask two different accuracy questions with rational enclosures."""
from audit import F,enclosure,inside,W,exact,word,keep,require,json,struct
from math import inf,nextafter
from collections import Counter

def atan_unit(n,t=45):
    # arctan(1/n) lies between consecutive partial sums.
    a=sum((F((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(t)),F(0))
    b=a+F((-1)**t,(2*t+1)*n**(2*t+1))
    return min(a,b),max(a,b)
def pi_bounds():
    # (5+i)^4 times (239-i) lies on the positive diagonal.
    x,y=1,0
    for n,m in [(5,1)]*4+[(239,-1)]:x,y=n*x-m*y,m*x+n*y
    require(x==y and x>0,'angle identity')
    a,b=atan_unit(5);c,d=atan_unit(239)
    require(0<4*a-d<4*b-c<1,'principal branch')
    scale=10**50
    return F((16*a-4*d)*scale//1,scale),F(-((-16*b+4*c)*scale//1),scale)
def requested(k,name,pi):
    lo,hi=sorted([k*p/180 for p in pi])
    a,b=enclosure(lo,name)
    return a-(hi-lo),b+(hi-lo)
def closer(x,y,lo,hi):
    if x==y:return 'same'
    half=(x+y)/2
    require(hi<half or lo>half,'increase accuracy')
    return 'room' if (hi<half)==(x<y) else 'native'
def encode(lo,hi):
    scale=10**38
    return [str(lo*scale//1),str(-((-hi)*scale//1))]
def interval(terms):
    l=h=0
    for w,(a,b) in terms:
        l+=min(w*a,w*b);h+=max(w*a,w*b)
    return l,h
def reference():
    d=pi_bounds()
    basis=[(F(13,4),F(-5,4),0),(1,1,F(-3,4)),(F(1,2),F(1,2),F(3,2)),(F(13,8),F(-5,8),0)]
    native={r['law']:r for r in json.loads((W/'native-stages.json').read_bytes())['rows']}
    data=json.loads((W/'measured.json').read_bytes())
    out=[]
    shared=[];alternate=[]
    for r in data:
        name=r['law'];other=native[name]
        for t,kind in [(3,'sine'),(4,'cosine')]:
            if other['values'][t]==r['wasm'][t]:
                v=word(r['wasm'][t])
                lo,hi=enclosure(exact(r['wasm'][2]),kind)
                if not inside(v,lo,hi):
                    candidates=[nextafter(v,side) for side in (-inf,inf) if inside(nextafter(v,side),lo,hi)]
                    require(len(candidates)==1,'shared value unresolved')
                    u=candidates[0]
                    l,h=encode(lo,hi)
                    require(inside(u,F(int(l),10**38),F(int(h),10**38)),'display enclosure')
                    shared.append([name,kind])
                    alternate.append(dict(law=name,kind=kind,both=r['wasm'][t],nearby=struct.pack('>d',u).hex(),low=l,high=h,digits=38))
        if not r['first']:continue
        k=F(name.split(':')[1]);s=requested(k,'sine',d);c=requested(k,'cosine',d)
        t,bracket=(3,s) if r['first']==['sine'] else (4,c)
        l,h=encode(*bracket)
        which=closer(exact(r['wasm'][t]),exact(other['values'][t]),F(int(l),10**38),F(int(h),10**38))
        result=[]
        for i,(constant,wc,ws) in enumerate(basis):
            lo,hi=interval([(constant,(1,1)),(wc,c),(ws,s)])
            result.append(closer(exact(r['output'][i]),exact(other['end'][i]),lo,hi))
        out.append(dict(law=name,atDegree=which,bound=[l,h],final=result))
    require(len(out)==21,'scope')
    keep(W/'shared.json',(json.dumps(alternate,separators=(',',':'))+'\n').encode())
    return dict(rows=out,pi=list(map(str,d)),sameOutsideCell=shared)
if __name__=='__main__':
    data=reference()
    print('Nearby candidates at exact degrees',Counter(r['atDegree'] for r in data['rows']))
    print('Shared trig results outside their nearest rounding cell at the received radians',data['sameOutsideCell'])
    for r in data['rows']:print(r['law'],r['atDegree'],*r['final'])
    keep(W/'requested.json',(json.dumps(data,separators=(',',':'))+'\n').encode())
