"""Typed rational calculations only. Called after regenerating the entire candidate record."""
from fractions import Fraction as F
from math import comb
import re
from confirm import parse,plus,value,plane,ensure

def number(t):
    a=F(t)
    return '('+str(a.numerator)+(f' / {a.denominator}' if a.denominator!=1 else '')+')'
def point(v):return '!₂['+','.join(number(t) for t in v)+']'
def hom(p):
    n=len(p)-1
    return '('+(' + '.join(number(c)+f'*a^{n-i}*b^{i}' for i,c in enumerate(p) if c) or '0')+')'
def poly(p):
    return '('+(' + '.join(number(c)+f'*(v 0)^{i}*(v 1)^{j}' for (i,j,_),c in sorted(p.items())) or '0')+')'
def leaves(a,tree):
    todo=iter(tree)
    def visit(v,t):
        n=len(v)-1
        branch=next(todo)
        if branch=='L':
            ensure(all(c>=0 for c in v),'negative coefficient')
            return [t+'intro a b ha hb',t+'calc',t+'  (0 : ℝ) ≤ '+hom(v)+' := by '+('positivity' if any(v) else 'exact le_rfl'),t+'  _ = _ := by ring']
        ensure(branch=='I','subdivision unresolved')
        l=[sum(v[j]*comb(n-j,k-j)*2**(n-k) for j in range(k+1)) for k in range(n+1)]
        r=[sum(v[j]*comb(j,k)*2**k for j in range(k,n+1)) for k in range(n+1)]
        return [t+'apply (halves _).mpr',t+'constructor']+visit(l,t)+visit(r,t)
    rows=visit(a,'  ')
    ensure(not list(todo),'unused tree')
    return rows

def wedge(c,eta,constant):
    s='b' if c['sign']==1 else '(-b)'
    k='+' if c['side']==1 else '-'
    name='wedge'+('Pos' if c['sign']==1 else 'Neg')+('Plus' if k=='+' else 'Minus')
    g,r=[list(map(F,c[n])) for n in ('square','reduced')]
    fn=f'fun a b => (den a {s})^2 * ({eta} {k} u (ray a {s}))'
    if constant and not any(r):
        return [f'theorem {name} : Good ({fn}) := by','  intro a b _ _','  dsimp only','  rw [projected _ (plane _ _)]','  norm_num','']
    # Underscored binders permit constant factors.
    anon=lambda p:hom(p).replace('a^','aa^').replace('b^','bb^')
    old='  refine restore_square _ (fun aa bb => '+anon(g)+') (fun aa bb => '+anon(r)+') '+str(c['powerOfA'])+' ?_ ?_'
    rows=[f'theorem {name} : Good ({fn}) := by',old,
        '  · intro a b',
        '    by_cases nz : a ≠ 0 ∨ b ≠ 0',
        f'    · have hp : 0 < den a {s} := positive (by simpa using nz)',
        '      rw [projected _ (plane _ _)]',
        '      norm_num [ray]',
        '      field_simp',
        '      unfold den',
        '      ring',
        '    · push Not at nz',
        '      norm_num [nz.1,nz.2,den]']
    return rows+leaves(r,c['tree'])+['']

def build(job,r,t,ns='Selected'):
    ensure(re.fullmatch(r'Selected[0-9]*',ns),'name')
    ensure(job['admissible']!='open','open cases have no affirmative certificate')
    # Emit only exact numbers, a fixed choice of operations and a validated,
    # regenerated expression from the grammar. Notes and filenames never enter Lean.
    j=job
    expr=j['expression']
    ensure(re.fullmatch(r'[()0123456789 +*/^:bℝ-]+',expr),'syntax')
    e=parse(expr,True);ensure(e==parse(j['formula']),'candidate input')
    err=plus(e,parse('x/2'),-1)
    pl=plane(err)
    for i,v in enumerate(['_x','_y','_z']):expr=expr.replace('(b '+str(i)+')',v)
    ensure('b' not in expr,'slot')
    out=['import Candidate','','noncomputable section','namespace WindowBridge.'+ns,
       'open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate',
       'set_option maxHeartbeats 4200000','',
       'def returned (_x _y _z : ℝ) : ℝ := '+expr,
       'def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2','']
    emit=lambda *lines:out.extend(lines)
    test=lambda s,b:s if b else '¬ ('+s+')'
    emit('theorem target : '+test('|u '+point(t['required'])+'| ≤ '+number(t['limit']),j['atTarget'])+' := by',
        '  norm_num [u,returned]','')
    probes=[]
    for o in t['observed']:
        l,h=map(number,o['signed'])
        p=point(o['position'])
        probes.append(f'({l} ≤ e {p} ∧ e {p} ≤ {h})')
    emit('def observed (e : V → ℝ) : Prop := '+(' ∧ '.join(probes) or 'True') if probes else 'def observed (_e : V → ℝ) : Prop := True',
         'theorem readings : '+test('observed u',j['fitsRows'])+' := by',
         '  norm_num [observed,u,returned]' if probes else '  exact True.intro','')
    model=r['model'];eta=number(r.get('allowance',0))
    if model!='direct':
        emit('theorem projected (v : V) (h : InPlane v) : u v = '+poly(pl)+' := by',
              '  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith',
              '  rw [u,hz]','  unfold returned','  ring','')
        deg=max(map(sum,pl),default=0)
        if deg<=2:
            coeffs=[pl.get((i,j,0),0) for i,j in [(2,0),(0,2)]]+[0,pl.get((1,1,0),0),0,0]+[pl.get((1,0,0),0),pl.get((0,1,0),0),0,pl.get((0,0,0),0)]
            emit('theorem shape : QuadraticOn planeSet u := by',
                 '  refine ⟨'+','.join(map(number,coeffs))+',?_⟩',
                 '  intro v hv','  rw [projected v hv]','  ring','')
        else:
            def select():
                for slope in range(5):
                    for first in (0,1):
                        vs=[(x,x*slope,9-2*x*(1+slope)) for x in range(first,first+4)]
                        a,b,c,d=(value(pl,v) for v in vs)
                        if a-3*b+3*c-d:return vs
                raise ValueError('no third difference')
            emit('theorem shape : ¬ QuadraticOn planeSet u := by',
                 '  rintro ⟨a,b,c,d,e,f,g,h,i,j,q⟩')
            for i,v in enumerate(select()):
                emit('  have h'+str(i)+' := q '+point(v)+' (by norm_num [planeSet,InPlane])')
            emit('  norm_num [u,returned] at h0 h1 h2 h3','  linarith only [h0,h1,h2,h3]','')
    state=j['region']['status']
    if model=='line':
        cond=f'|e blueOut| ≤ {eta} ∧ |e other| ≤ {eta}'
        emit('def location (e : V → ℝ) : Prop := '+cond,
             'theorem region : '+test('location u',state=='holds')+' := by',
             '  norm_num [location,u,returned,blueOut,other]','')
    if model in ('band','plane'):
        emit('def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ '+eta,'')
        if state=='fails':
            b=point(j['region']['witness']['xyz'])
            emit('theorem region : ¬ location u := by',
                f'  have h : onCircle {b} := (exact_on_plane _ (by norm_num [InPlane])).mp (by norm_num [CircleOnly,lastX])',
                '  intro h₁','  have v := h₁ _ h','  norm_num [u,returned] at v','')
        elif state=='holds' and deg<=2:
            if 'records' not in j['region']:
                coeff=number(value(pl,(4,0,1)))
                emit('theorem region : location u := by','  intro v hv',
                    '  have hp := (plane_iff v).mpr hv.1',
                    '  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at hp; linarith',
                    '  have eq : u v = '+coeff+' * rate v := by',
                    '    rw [projected _ hp,rate,hz]','    ring',
                    '  rw [eq,rate_ring hv]','  norm_num','')
            else:
                for c in j['region']['records']:out.extend(wedge(c,eta,deg==0))
                emit('theorem region : location u := by',
                    '  apply (band_iff u _).mpr','  intro a b ha hb',
                    '  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,',
                    '    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩','')
    pred='observed e' if model=='direct' else 'observed e ∧ QuadraticOn planeSet e ∧ location e'
    emit('def consistent (e : V → ℝ) : Prop := '+pred,
         'theorem evidence : '+test('consistent u',j['admissible']=='holds')+' := by')
    if model=='direct':emit('  exact readings')
    elif not j['fitsRows']:emit('  exact fun h => readings h.1')
    elif deg>2:emit('  exact fun h => shape h.2.1')
    elif state=='fails':emit('  exact fun h => region h.2.2')
    else:emit('  exact ⟨readings,shape,region⟩')
    emit('','end WindowBridge.'+ns,'')
    return '\n'.join(out)
