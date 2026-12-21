"""Tie the paired-angle example to four measured words and the actual angle identity."""
from audit import exact,json,require,keep,W
from prove import saved,check,compile_file,tempfile,Path,sha
measure=json.loads((W/'measured.json').read_bytes())
native=json.loads((W/'native-stages.json').read_bytes())['rows']
def one(i,rows):return next(r for r in rows if r['law']=='turn:'+str(i))
def word(i,source,k):
    words=one(i,native if source=='native' else measure)
    tag=('values' if source=='native' else 'wasm') if k<26 else ('end' if source=='native' else 'output')
    return '('+str(exact(words[tag][k if k<26 else 3]))+')'
def body():
    r=word(58,'room',3);c=word(328,'room',4)
    n=word(58,'native',3);m=word(328,'native',4)
    require(n==m,'pair changed')
    return f"""import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

noncomputable section
namespace WindowBridge.TwoTurns
open Real

theorem requested :
    sin (58 * π / 180) = cos (328 * π / 180) := by
  rw [show 58 * π / 180 = π/2 - 32 * π / 180 by ring,
      show 328 * π / 180 = 2 * π - 32 * π / 180 by ring,
      Real.sin_pi_div_two_sub, Real.cos_two_pi_sub]

/-- These rational numbers are the exact values of the recorded words.
    No premise states that either runtime evaluated a real sine exactly. -/
theorem straddle :
    ({r} : ℝ) - {n} = 1/2^53 ∧
    ({m} : ℝ) - {c} = 1/2^53 ∧
    (({r} : ℝ) + {c})/2 = {n} := by
  norm_num

theorem different_fates :
    ({word(58,'room',26)} : ℝ) = {word(58,'native',26)} ∧
    ({word(328,'room',26)} : ℝ) - {word(328,'native',26)} = 1/2^52 := by
  norm_num

end WindowBridge.TwoTurns
"""
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='two-turns-') as td:
        root=Path(td);code=body().encode()
        (root/'TwoTurns.lean').write_bytes(code)
        compile_file(root,'TwoTurns')
        report=check(root,'TwoTurns','WindowBridge.TwoTurns')
        report['source_tables']={f:sha((W/f).read_bytes()) for f in ['native-stages.json','measured.json']}
        keep(W/'TwoTurns.lean',code)
        saved(W/'pair.json',report)
