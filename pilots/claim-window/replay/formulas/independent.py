"""A second parser and sparse polynomial calculator. No execution of user input."""
from fractions import Fraction as F
import re,ast,itertools,json,sys
from pathlib import Path
def ensure(b,msg):
    if not b:raise ValueError(msg)
def clean(v):return {k:x for k,x in v.items() if x}
def plus(a,b,sign=1):
    return clean({k:a.get(k,0)+sign*b.get(k,0) for k in set(a)|set(b)})
def times(a,b):
    v={}
    for i,x in a.items():
        for j,y in b.items():
            k=tuple(m+n for m,n in zip(i,j))
            ensure(sum(k)<=4,'out of scope')
            v[k]=v.get(k,0)+x*y
    return clean(v)
def parse(raw,translated=False):
    if translated:
        raw=re.sub(r'\(b ([012])\)',lambda m:'xyz'[int(m[1])],raw)
        raw=raw.replace(' : ℝ','').replace('·','*').replace('−','-')
    ensure(len(raw)<18000 and re.fullmatch(r'[\sxyz0-9+*/^()\-]+',raw) and '**' not in raw,'unexpected grammar')
    def lit(n):return clean({(0,0,0):F(n)})
    def visit(node):
        if isinstance(node,ast.Name):
            ensure(node.id in ['x','y','z'],'invalid slot')
            return {tuple(int(k==node.id) for k in 'xyz'):F(1)}
        if isinstance(node,ast.Constant):
            ensure(type(node.value)==int,'not an integer')
            return lit(node.value)
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):return times(lit(-1),visit(node.operand))
        if isinstance(node,ast.BinOp):
            a=visit(node.left)
            if isinstance(node.op,ast.Pow):
                ensure(isinstance(node.right,ast.Constant) and type(node.right.value)==int and 0<=node.right.value<=4,'power')
                v=lit(1)
                for _ in range(node.right.value):v=times(v,a)
                return v
            if isinstance(node.op,ast.Div):
                ensure(isinstance(node.right,ast.Constant) and type(node.right.value)==int and node.right.value>0,'denominator')
                return times(a,lit(F(1,node.right.value)))
            b=visit(node.right)
            if isinstance(node.op,ast.Mult):return times(a,b)
            if isinstance(node.op,(ast.Add,ast.Sub)):return plus(a,b,-1 if isinstance(node.op,ast.Sub) else 1)
        raise ValueError('outside polynomial grammar')
    return visit(ast.parse('('+raw.replace('^','**')+')',mode='eval').body)
def value(poly,v):
    return sum((a*v[0]**i*v[1]**j*v[2]**k for (i,j,k),a in poly.items()),F(0))
def verify(details):
    poly=parse(details['input'])
    err=plus(poly,parse('x/2'),-1)
    ensure(poly==parse(details['expression'],True)==parse(details['normalized'],True),'expression translation')
    ensure(err==parse(details['error'],True),'error mismatch')
    ensure(max(map(sum,err),default=0)==details['degree'],'degree mismatch')
    a,p,r=[parse(details[k],True) for k in ('circleFactor','planeFactor','remainder')]
    P=parse('2*x+2*y+z-9')
    Q=parse('2*(x*x+y*y+z*z)-x*(2*x+2*y+z)')
    ensure(err==plus(plus(times(a,Q),times(p,P)),r),'division identity')
    for where,c in details['coverage'].items():
        if c['status']=='equal':
            if where=='space':ensure(not err,'space')
            if where=='plane':ensure(not a and not r,'plane')
            if where=='circle':ensure(not r,'circle')
        elif c['status']=='different':
            w=c['witness'];x,y,z=v=tuple(F(q) for q in w['xyz'])
            ensure(where=='space' or 2*x+2*y+z==9,'off plane')
            ensure(where!='circle' or (x-F(13,4))**2+(y-1)**2+(z-F(1,2))**2==F(45,16),'off circle')
            ensure(value(poly,v)==F(w['got'])!=F(w['expected'])==x/2 and value(err,v)==F(w['difference']),'witness')
        else:raise ValueError('no conclusive certificate')
    for w in details['sample']:
        v=tuple(F(q) for q in w['xyz'])
        ensure(value(poly,v)==F(w['got']) and value(err,v)==F(w['difference']) and v[0]/2==F(w['expected']),'probe')
def verify_source(detail,src):
    verify(detail)
    line=re.findall(r'^def returned \(_?b : V\) : ℝ := (.*)$',src,re.M)
    ensure(line==[detail['expression']] and parse(line[0],True)==parse(detail['input']),'different candidate body')
    dom=detail['domain']
    verdict='¬ ' if detail['coverage'][dom]['status']=='different' else ''
    ensure('theorem verdict : '+verdict+'Keeps returned .'+dom+' := by' in src,'verdict')
if __name__=='__main__':
    count=0
    for l in sys.stdin:
        case=json.loads(l);verify_source(case['detail'],case['lean']);count+=1
    ensure(count>0,'no cases')
    print('PASS',count,'reparsed inputs, emitted bodies, coefficient identities, witnesses and probe lists.')
