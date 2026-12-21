"""Generate theorems only from freshly replayed numeric words of the bundled examples."""
from pathlib import Path
from fractions import Fraction as F
import json,math,struct,tempfile,shutil
from fixtures import examples
from verify_words import require,binary,digest,load,W,HERE as H
import kernel as K

def value(w):return F(binary(w))
def tag(row):
    a,b,c=row['input']
    nums=[4*value(t) for t in (a,b,c)]
    require(all(n.denominator==1 for n in nums),'quarter input')
    def nz(s):return 'true' if s=='8000000000000000' else 'false'
    return '(('+','.join(map(str,nums))+'),'+nz(b)+','+nz(c)+')'
def build(results):
    out=['import BinaryCircle','','noncomputable section','namespace WindowBridge.Observed',
      'open CollisionRing RoomA BinaryCircle','set_option maxRecDepth 12000','set_option maxHeartbeats 4200000','',
      '/- A trace records a particular run. The link from the live function to',
      '  these observed results is a hypothesis, stated with every claim. -/',
      'def Recorded (log : List (Ticket × ℤ)) (f : V → Bool → Bool → Option ℝ) : Prop :=',
      '  ∀ r ∈ log, f (velocity r.1.1) r.1.2.1 r.1.2.2 = some ((r.2:ℝ)/8)','',
      'theorem complete_log {log : List (Ticket × ℤ)} {f : V → Bool → Bool → Option ℝ}',
      '    (all : ∀ c ∈ tickets, (c, c.1.1) ∈ log) (link : Recorded log f) : Satisfies f := by',
      '  apply (all_twelve f).mpr','  intro c hc','  unfold Reads',
      '  have e := link (c,c.1.1) (all c hc)','  rw [e]','  congr 1',
      '  norm_num [lastX,velocity]','  ring','']
    for name in ['half','sign','circle']:
        scores=[]
        for row in results['circle-'+name]['rows'][:12]:
            u=value(row['output'])*8
            require(u.denominator==1,'eighth output')
            scores.append('('+tag(row)+','+str(u)+')')
        log=name+'Log'
        out.extend(['def '+log+' : List (Ticket × ℤ) :=','  ['+',\n   '.join(scores)+']',''])
        if name!='sign':
            out.extend(['theorem '+name+'_observed {f : V → Bool → Bool → Option ℝ}',
                 '    (link : Recorded '+log+' f) : Satisfies f :=','  complete_log (by decide) link',''])
        else:
            out.extend(['theorem sign_observed {f : V → Bool → Bool → Option ℝ}',
                '    (link : Recorded signLog f) : ¬ Satisfies f := by',
                '  intro ok','  let c : Ticket := ((18,0,0),true,true)',
                '  have a := (all_twelve f).mp ok c (by decide)',
                '  have b := link (c,19) (by decide)',
                '  unfold Reads at a','  rw [a] at b','  norm_num [c,lastX,velocity] at b',''])
    observed=results['circle-pal']['rows']
    def pair(row):
        x,o=map(value,[row['input'][0],row['output']])
        d=math.lcm(x.denominator,o.denominator)
        return f'({x*d},{o*d},{d})'
    old=next(t for t in observed if t['label']=='turn:17')
    v='!₂['+','.join('('+str(value(w))+')' for w in old['input'])+']'
    out.extend(['/- Common-denominator numerators for velocity and position, followed',
                '   by the denominator. All 365 calls are retained, including repeats. -/',
                'def measured : List (ℤ × ℤ × ℤ) :=',
                '  ['+',\n   '.join(map(pair,observed))+']','',
                'theorem count : measured.length = 365 := by decide','',
                'theorem observed_words : ∀ a ∈ measured, a.1 = 2*a.2.1 ∧ 0 < a.2.2 := by',
                '  decide','',
                'theorem half_position {a : ℤ × ℤ × ℤ} (ha : a ∈ measured)',
                '    (v : V) (matchX : v 0 = (a.1:ℝ) / a.2.2) :',
                '    lastX v = (a.2.1:ℝ) / a.2.2 := by',
                '  rw [lastX,matchX,(observed_words _ ha).1]',
                '  push_cast','  ring','',
                'def seventeen : V := '+v,
                'theorem seventeen_reading : lastX seventeen = '+str(value(old['output']))+' := by',
                '  norm_num [lastX,seventeen]','',
                'theorem seventeen_residual :',
                '    2*seventeen 0 + 2*seventeen 1 + seventeen 2 - 9 = -1/2^52 := by',
                '  norm_num [seventeen]','',
                'theorem seventeen_is_outside : ¬ InPlane seventeen ∧ ¬ onCircle seventeen := by',
                '  have off : ¬ InPlane seventeen := by norm_num [InPlane,seventeen]',
                '  exact ⟨off,fun h => off ((plane_iff _).mpr h.1)⟩','',
                'end WindowBridge.Observed',''])
    return '\n'.join(out)
def regenerate():
    results=examples()
    code=build(results).encode()
    path=W/'Observed.lean'
    if path.exists():require(path.read_bytes()==code,'previously written statement differs')
    else:
        with path.open('xb') as f:f.write(code)
def prove(tmp):
    regenerate()
    K.prepare(tmp)
    K.compile_local(tmp,'BinaryCircle')
    record=K.certify(tmp,'Observed')
    record['imports']['BinaryCircle.lean']=digest((W/'BinaryCircle.lean').read_bytes())
    record['runs']={k:digest((H/('circle-'+k+'.json')).read_bytes()) for k in ['pal','half','circle','sign']}
    K.saved(W/'observed.json',record)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='claim-runtime-') as td:prove(Path(td))
