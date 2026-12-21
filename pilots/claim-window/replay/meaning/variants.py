"""Controlled edits of the pinned PAL example, for evaluation only."""
from pathlib import Path
import re
TARGET='WindowBridge.discarded_distance'
FUNCTION='WindowBridge.lastX'
cases=('original','newProof','weaker','omitted','premise','definition','circular',
       'reverseGuard','scale','decimal','plane','composed','echo','unknown')
def change(text,a,b):
    if text.count(a)!=1:raise ValueError(a)
    return text.replace(a,b)
def rewrite(src,case):
    if case not in cases:raise ValueError(case)
    a='dist other blueOut ^ 2=81/8'
    if case=='newProof':return change(src,'^ 2=81/8 := by','^ 2=81/8 := by\n  apply Eq.symm')
    if case=='weaker':return change(src,a,'dist other blueOut ^ 2≤11')
    if case=='premise':return change(src,'theorem discarded_distance :','theorem discarded_distance (_extra : True) :')
    if case=='unknown':return change(src,a,'dist other blueOut ^ 2≤12')
    if case=='echo':
        return rewrite(src,'circular').replace('(given :','(borrowed :').replace(':= given',':= id borrowed')
    if case=='circular':
        return src.split('theorem discarded_distance :')[0]+"""theorem discarded_distance (given : dist other blueOut ^ 2 = 81/8) :
    dist other blueOut ^ 2 = 81/8 := given

end WindowBridge
"""
    if case in ('definition','composed'):src=change(src,'ℝ := b 0/2','ℝ := b 0/2 + 0')
    if case=='plane':
        src=change(src,'ℝ := b 0/2','ℝ := b 0/2 + (2*b 0+2*b 1+b 2-9)')
        src=change(src,'(by unfold lastX;ring)','(by unfold lastX; linarith)')
    if case=='reverseGuard':src=change(src,'theorem discarded_distance :','theorem discarded_distance (_denied : ¬ dist other blueOut ^ 2 = 81/8) :')
    if case in ('scale','composed'):src=change(src,a,'8 * dist other blueOut ^ 2 = 81')
    if case=='decimal':src=change(src,a,'dist other blueOut ^ 2 = 10.125')
    return src
