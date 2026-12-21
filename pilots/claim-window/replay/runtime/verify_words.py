"""Second arithmetic check of saved measurements. Does not execute the selected binary."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
from struct import unpack
import sys,json,math
HERE=Path(__file__).resolve().parent
W=HERE.parents[1]/'work/claim-window-runtime'
Q=HERE.parent/'domains'
def require(b,s):
    if not b:raise ValueError(s)
def digest(b):return sha256(b).hexdigest()
def load(b):
    def pairs(items):
        out=dict(items);require(len(out)==len(items),'repeated key')
        return out
    return json.loads(b,object_pairs_hook=pairs)
def binary(x):
    v=unpack('>d',bytes.fromhex(x))[0]
    require(math.isfinite(v),'finite result')
    return v
def inspect(d,q,key):
    meta=load((W/'programs.json').read_bytes())
    require(d['format']=='claim-window.execution/1' and d['request']==key and q['target']==d['target']=='WindowBridge.lastX','request mismatch')
    require(q['domain']==d['domain'] and d['expression']==q['originalDigest']=='636e63d7994307dfde04e26cbc713dad4e938c2891a983c91494ccf3a4650d20','scope mismatch')
    require(d['rule']==load((W/'eight.json').read_bytes())['replay']['raw'],'proof revision')
    ident=d['identity'];mode=ident['kind'];snap=d.get('snapshot')
    require(ident['selected']==(meta['page'] if ident['container']=='PAL-Room-00.html' else ident['binary']),'file identity')
    if ident['key']!='user':
        ref=meta['artifacts'][ident['key']]
        require(ident['binary']==ref['sha'] and ident['bytes']==ref['size'],'module identity')
    require(mode in ('room','function'),'mode')
    domain=d['domain']; ordered=d['rows']
    if mode=='room':
        names=[snap['law']] if snap else ['smooth','swap','off','turn:-90','turn:53.13010235415598']+['turn:'+str(i) for i in range(360)]
        if snap:require(snap['scene'] in ('reference','mirror') and snap['frames']==126,'scope of saved run')
        require(d['identity']['binary']==meta['artifacts']['pal']['sha'],'different PAL')
    else:names=['case '+str(i) for i in range(1,13)]+['plane point','half step','zero vector']
    require([r['label'] for r in ordered]==names,'incomplete plan')
    distinct=set();points=set();counts=Counter()
    for i,row in enumerate(ordered):
        v=tuple(binary(w) for w in row['input']);a=binary(row['output'])
        x,y,z=map(F,v);out=F(a)
        require(all(float(t).hex()==n.hex() for t,n in zip(row['xyz'],v,strict=True)) and float(row['value']).hex()==a.hex(),'display')
        errors=(2*x+2*y+z-9,2*(x**2+y**2+z**2)-9*x)
        plane=errors[0]==0
        circle=plane and (x-F(13,4))**2+(y-1)**2+(z-F(1,2))**2==F(45,16)
        inside={'circle':circle,'plane':plane,'space':True}[domain]
        t=[4*x,4*y,4*z,math.copysign(1,v[1])==-1 and not y,math.copysign(1,v[2])==-1 and not z]
        ticket=1+meta['rows'].index(t) if circle else None
        if circle:distinct.add(ticket);points.add(v)
        if mode=='function':
            if i<12:require(ticket==i+1,'signed input')
            elif i==12:require(v==(4,0,1),'plane point')
            elif i==13:require((x,y,z)==(F(1,2**1074),F(9,2),F(-1,2**1073)),'grid point')
            else:require(v==(0,0,0),'space point')
        else:
            require(row['time']==[0.5,1] and row['smooth']==(v==(2,2,-1 if snap and snap['scene']=='mirror' else 1)) and len(row['responses'])==3,'observed run')
        ok=out==x/2
        require(row['ticket']==ticket and row['plane']==plane and row['circle']==circle and row['inScope']==inside,'membership')
        require((F(row['planeGap']),F(row['circleGap']))==errors,'residuals')
        require(F(row['expected'])==x/2 and F(row['difference'])==out-x/2 and row['equal']==ok,'formula answer')
        s,t0,u=v
        fp=2*s+2*t0+u==9 and 2*(s*s+t0*t0+u*u)==9*s
        require(row['floatCircle']==fp,'rounded diagnostic')
        if inside:counts['tested']+=1;counts['pass']+=ok
        if i>=5 and mode=='room':
            counts['float']+=fp;counts['circle']+=circle;counts['match']+=ok
    summary=dict(runs=len(ordered),considered=counts['tested'],agree=counts['pass'],fail=counts['tested']-counts['pass'],
         distinct=sorted(distinct),geometric=len(points),angleSweep=None)
    if mode=='room' and not snap:summary.update(angleSweep=dict(total=360,floatCircle=counts['float'],exactCircle=counts['circle'],matching=counts['match']))
    status='counterexample' if summary['fail'] else 'observed' if mode=='room' else 'covered' if domain=='circle' else 'partial'
    require(summary==d['totals'] and status==d['status'],'conclusion')
    return status
if __name__=='__main__':
    q,k,p,c=sys.argv[1:]
    a,b=[Path(f).read_bytes() for f in (q,p)]
    require(digest(a)==k and digest(b)==c,'fingerprint mismatch')
    print('Arithmetic on the retained words only.',inspect(load(b),load(a),k))
