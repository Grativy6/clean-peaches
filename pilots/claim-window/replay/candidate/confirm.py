"""Verify evidence independently over rational coefficients. Use on known small files."""
from fractions import Fraction as F
from pathlib import Path
from math import comb
from collections import Counter
import sys,json,hashlib
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'formulas'))
from independent import parse,plus,value,times,ensure
def hom(p,a,b):
    return sum(c*a**(len(p)-i-1)*b**i for i,c in enumerate(p))
def ray(a,b):
    d=10*a*a+16*a*b+10*b*b
    x=2+F(9*a*a,d);y=2+F(9*a*b,d)
    return d,(x,y,9-2*x-2*y)
def plane(err):
    step=parse('9-2*x-2*y')
    e={}
    for (i,j,k),v in err.items():
        t={(i,j,0):v}
        for _ in range(k):t=times(t,step)
        e=plus(e,t)
    return e

def testtree(p,s):
    # Direct binomial identities, a second way to check the leaf coefficients.
    def visit(i,u,level):
        ensure(i<len(s) and level<=42,'excessive depth')
        t=s[i];i+=1
        if t=='L':
            ensure(all(c>=0 for c in u),'negative leaf')
            return i
        ensure(t=='I','unproved leaf')
        n=len(u)-1
        l=[sum(u[j]*comb(n-j,k-j)*2**(n-k) for j in range(k+1)) for k in range(n+1)]
        r=[sum(u[j]*comb(j,k)*2**k for j in range(k,n+1)) for k in range(n+1)]
        return visit(visit(i,l,level+1),r,level+1)
    ensure(visit(0,p,0)==len(s),'tree suffix')

def verify(w):
    r,t,j=w['spec'],w['comparison'],w['job']
    ensure(j['formulaPin']==hashlib.sha256(j['formula'].encode()).hexdigest(),'formula fingerprint')
    p=parse(j['formula']);err=plus(p,parse('x/2'),-1);pl=plane(err)
    ensure(parse(j['expression'],True)==p and parse(j['error'],True)==err,'expression mismatch')
    ensure(parse(j['planeError'],True)==pl,'plane substitution')
    degree=max(map(sum,pl),default=0)
    ensure(j['planeDegree']==degree and j['degree']==max(map(sum,err),default=0),'degree')
    ensure(j['request']==t['request'] and j['rangeStatus']==t['status'],'wrong request or range')
    def one(o,where=None):
        v=tuple(F(x) for x in o['xyz'])
        if where is not None:ensure(v==where,'location mismatch')
        e=value(err,v)
        ensure(F(o['error'])==e and F(o['expected'])==v[0]/2 and F(o['got'])==v[0]/2+e,'value')
        return e
    def onring(v):
        x,y,z=v
        ensure(2*x+2*y+z==9 and (x-F(13,4))**2+(y-1)**2+(z-F(1,2))**2==F(45,16),'missing circle membership')
    target=one(j['target'],tuple(F(v) for v in t['required']))
    ensure(j['atTarget']==(abs(target)<=F(t['limit'])),'target')
    ensure(len(j['probes'])==5,'probe count')
    for o in j['probes']:onring(tuple(map(F,o['xyz'])));one(o)
    ensure(len(j['rows'])==len(t['observed']),'length')
    for row,old in zip(j['rows'],t['observed']):
        v=one(row,tuple(map(F,old['position'])))
        l,u=map(F,old['signed'])
        ensure(row['allowed']==old['signed'] and row['inside']==(l<=v<=u),'row')
    ok=all(a['inside'] for a in j['rows'])
    ensure(j['fitsRows']==ok,'row collision')
    model=r['model'];reg=j['region']
    shape='unused' if model=='direct' else 'holds' if degree<=2 else 'fails'
    ensure(shape==j['degreeCondition'],'degree decision')
    eta=F(r.get('allowance','0'))
    if model=='direct':ensure(reg==dict(status='unused'),'direct')
    elif model=='line':
        pts=[(2,2,1),(F(17,4),F(-1,4),1)]
        vals=[one(o,v) for o,v in zip(reg['values'],pts,strict=True)]
        ensure(reg['status']==('holds' if max(map(abs,vals))<=eta else 'fails'),'two values')
    elif reg['status']=='fails':
        o=reg['witness'];v=tuple(map(F,o['xyz']))
        onring(v)
        ensure(abs(one(o))>eta,'counterexample')
    elif reg['status']=='holds':
        if reg.get('reason')=='zero circle remainder':
            # The degree of the cleared expression in t is at most 8.
            ensure(all(not value(err,ray(1,j)[1]) for j in range(-4,5)),'not zero')
        else:
            ensure(degree<=2,'unproved degree')
            charts=reg['records']
            ensure(len(charts)==4 and {(x['sign'],x['side']) for x in charts}=={(i,k) for i in (1,-1) for k in (1,-1)},'incomplete')
            for c in charts:
                u,g,b=[list(map(F,c[n])) for n in ('original','square','reduced')]
                n=c['powerOfA']
                ensure(len(u)==5 and type(n) is int and 0<=n<=4 and g and b and 2*(len(g)-1)+len(b)-1+n==4,'degree ledger')
                # Each identity of degree at most four has five distinct test values.
                for i in range(-2,3):
                    d,v=ray(1,c['sign']*i)
                    ensure(hom(u,1,i)==d*d*(eta+c['side']*value(err,v))==hom(g,1,i)**2*hom(b,1,i),'ray or factor identity')
                testtree(b,c['tree'])
    else:ensure(reg['status']=='open','unknown state')
    actual='fails' if not ok or 'fails' in [shape,reg['status']] else 'open' if reg['status']=='open' else 'holds'
    ensure(actual==j['admissible'],'admission')
    return model,actual,j['atTarget']
if __name__=='__main__':
    count=Counter()
    for line in sys.stdin:
        if line.strip():
            m,status,x=verify(json.loads(line));count[status,x]+=1
    ensure(count.total()==696 and all(count[m,x]>0 for m in ['holds','fails'] for x in [True,False]),'coverage')
    print('PASS 696 formulas under four models. Assumptions and target answer:',dict(count))
