import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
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
    ((3819269089842339/4503599627370496) : ℝ) - (7638538179684677/9007199254740992) = 1/2^53 ∧
    ((7638538179684677/9007199254740992) : ℝ) - (1909634544921169/2251799813685248) = 1/2^53 ∧
    (((3819269089842339/4503599627370496) : ℝ) + (1909634544921169/2251799813685248))/2 = (7638538179684677/9007199254740992) := by
  norm_num

theorem different_fates :
    ((5826759268891363/4503599627370496) : ℝ) = (5826759268891363/4503599627370496) ∧
    ((4931306213325595/4503599627370496) : ℝ) - (2465653106662797/2251799813685248) = 1/2^52 := by
  norm_num

end WindowBridge.TwoTurns
