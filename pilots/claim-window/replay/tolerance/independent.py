"""Direct calculation on constraints using Fractions, independent of the JavaScript arithmetic."""
import json,sys
from fractions import Fraction as F
from collections import defaultdict, Counter
def coords(x,y):
    x,y=F(x),F(y)
    return x,y,F(9)-2*x-2*y
def scale(b):
    x,y,z=b
    return F(45,16)-(x-F(13,4))**2-(y-1)**2-(z-F(1,2))**2
def inside(a,b,c):return a<=b<=c
def chord(r,t,limit,target):
    # Fit the unique univariate quadratic through each of the eight corners.
    # The JS implementation instead uses the absolute weights for the radius.
    from itertools import product
    from math import prod
    x,y,z=target
    ends=F(r['eta'])
    row=[(F(o['input']['center']),F(o['input']['radius'])) for o in t['observed']]
    assert row
    assert all(coords(o['input']['x'],o['input']['y'])==(4,0,1) for o in t['observed'])
    def clip(idx):return max(row[i][0]-row[i][1] for i in idx),min(row[i][0]+row[i][1] for i in idx)
    l,h=clip(range(len(row)))
    if l>h:
        assert t['status']=='inconsistent' and not t['passExample'] and not t['failExample']
        i,j=clip([k-1 for k in t['conflict']['rows']])
        assert i>j
        return t['status']
    assert (l,h)==clip([i-1 for i in t['endpoints'].values()])
    nodes=[F(2),F(17,4),F(4)]
    def interpolate(a,b,s):
        return sum(v*prod((x-p)/(q-p) for p in nodes if p!=q) for q,v in zip(nodes,(a,b,s)))
    def cost(a):return [interpolate(i,j,s) for i,j,s in product([-a,a],[-a,a],[l,h])]
    if z==1:
        c=cost(ends)
        a,b=min(c),max(c)
        assert list(map(F,t['interval']))==[a,b]
        assert F(t['price'])==max(map(abs,c))
        assert t['status']==('within' if all(abs(v)<=limit for v in c) else 'outside' if a>limit or b< -limit else 'mixed')
        d=t['chord']
        if d['maxEta'] is not None:
            cap=F(d['maxEta'])
            assert max(map(abs,cost(cap)))==limit and max(map(abs,cost(cap+F(1,10**24))))>limit
        elif d['fixedTooLarge']:assert max(map(abs,cost(0)))>limit
        else:assert x==4 and max(map(abs,cost(10**30)))<=limit
    else:
        assert r['model']=='line' and t['status']=='unbounded'
    assert bool(t['passExample'])==(t['status']!='outside')
    assert bool(t['failExample'])==(t['status']!='within')
    for w in [t['passExample'],t['failExample'],*t.get('rangeWitnesses',[])]:
        if not w:continue
        a,b=map(F,w['ends']);s=F(w['sourceError']);k=F(w['tilt'])
        assert l<=s<=h and max(abs(a),abs(b))<=ends and (k==0 or r['model']=='line')
        assert all(F(v)==s for v in w['rowValues'])
        # Evaluate Room A's representative independently, including tilt.
        X,Y=(27-8*x-2*z)/3,2*z-1
        v=(a+b)/2+(a-b)*X*(8+Y)/54+(s-(a+8*b)/9)*scale(target)+k*(z-1)
        assert F(w['targetError'])==v and F(w['returned'])==v+x/2 and w['within']==(abs(v)<=limit)
        if z==1:assert interpolate(a,b,s)==v
    return t['status']

def check(line):
    r,t=line['request'],line['result']
    plane=r['model']=='plane'
    limit=F(r['delta']);target=coords(r['x'],r['y'])
    assert tuple(map(F,t['required']))==target
    if r['model'] in ('line','band'):return chord(r,t,limit,target)
    k=scale(target) if plane else F(1)
    assert F(t['targetRate'])==k
    def constraints(rows):
        groups=defaultdict(list)
        for row in rows:
            data=row['input']
            x=coords(data['x'],data['y'])
            m,e=F(data['center']),F(data['radius'])
            a=scale(x) if plane else F(1)
            groups[None if plane else x].extend([(a,m+e),(-a,e-m)])
        a,b=None,None
        for g,L in groups.items():
            if any(x==0 and y<0 for x,y in L):return False,None,None
            lo=max((y/x for x,y in L if x<0),default=None)
            hi=min((y/x for x,y in L if x>0),default=None)
            if lo!=None and hi!=None and lo>hi:return False,None,None
            if g==(None if plane else target):a,b=lo,hi
        return True,a,b
    ok,lo,hi=constraints(t['observed'])
    if not ok:
        assert t['status']=='inconsistent' and not t['passExample'] and not t['failExample']
        hits=t['conflict']['rows']
        assert not constraints([t['observed'][j-1] for j in hits])[0]
        return 'inconsistent'
    if not k:a=b=F(0)
    elif lo is None:
        assert t['status']=='unbounded' and t['interval'] is None
        a=b=None
    else:a,b=sorted([k*lo,k*hi])
    if a is not None:
        assert [F(v) for v in t['interval']]==[a,b]
        assert F(t['price'])==max(abs(a),abs(b))
        best='within' if inside(-limit,a,limit) and inside(-limit,b,limit) else 'outside' if a>limit or b< -limit else 'mixed'
        assert t['status']==best
        if k:
            hits=set(t['endpoints'].values())
            assert constraints([t['observed'][j-1] for j in hits])==(True,lo,hi)
    def verify(w):
        v=F(w['targetError']);assert w['within']==(abs(v)<=limit)
        assert F(w['returned'])==target[0]/2+v
        table={target:v}
        for obs,x in zip(t['observed'],w['rowValues'],strict=True):
            q=obs['input'];loc=coords(q['x'],q['y'])
            assert abs(F(q['center'])-F(x))<=F(q['radius'])
            assert table.setdefault(loc,F(x))==F(x)
        if plane:
            for loc,x in table.items():assert x==scale(loc)*F(w['sourceError'])
    assert bool(t['passExample'])==(t['status']!='outside')
    assert bool(t['failExample'])==(t['status']!='within')
    for w in [t['passExample'],t['failExample'],*t.get('rangeWitnesses',[])]:
        if w:verify(w)
    return t['status']
if __name__=='__main__':
    results=Counter()
    for line in sys.stdin:
        if line.strip():results[check(json.loads(line))]+=1
    assert len(results)==5 and results.total()==1450
    print('PASS independent direct inequalities, decision, active rows, conflict and witnesses.',dict(results))
