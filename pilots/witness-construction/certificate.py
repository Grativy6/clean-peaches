"""Exact finite oracles for the held-out response frames and signed-move certificates."""
import argparse
import json
from fractions import Fraction
from math import gcd, lcm
from pathlib import Path

def det(u, v):
    return u[0] * v[1] - u[1] * v[0]

def frame_result(vectors, claimed_area):
    if len(vectors) != 2 or any(len(v) != 3 for v in vectors):
        return False
    u, v = [[Fraction(str(x)) for x in vector] for vector in vectors]
    area = abs(det(u[1:], v[1:]))
    return u[0] == v[0] == 0 and area > 0 and area == Fraction(str(claimed_area))

def shift_result(fixture, counts):
    if len(counts) != 3:
        return False
    values = [Fraction(str(n)) for n in counts]
    if any(n.denominator != 1 for n in values):
        return False
    a, b, n = values
    x, y = fixture["move"]
    actual = [fixture["hStep"] * a + x * n, fixture["vStep"] * b + y * n]
    return actual == fixture["target"]

def check_fixture(f):
    if f["family"] == "frame":
        _, x, y = f["seed"]
        k, d = f["scale"], f["twist"]
        u = [0, k*x, k*y]
        ju = [0, -d*u[2], u[1]]
        formula = k*k*(x*x+d*y*y)
        assert frame_result([u,ju],formula)
        # An independent permitted construction first subtracts the reference component.
        assert frame_result([[0,x,y],[0,-d*y,x]],x*x+d*y*y)
        assert not frame_result([u,[0,k*u[1],k*u[2]]],formula)
        assert not frame_result([u,ju],formula+1)
        assert not frame_result([f["seed"],ju],formula)
        return {"registered_plane_pair":[u,ju],"absolute_minor":formula,
                "before_and_unmatched":"D(h)=0, J(h)=h; their allowed closure stays on the reference line."}
    h,v=f["hStep"],f["vStep"]
    p,q=f["move"]
    x,y=f["target"]
    period=lcm(h//gcd(h,p),v//gcd(v,q))
    solutions=[]
    for n in range(period):
        if (x-p*n)%h==0 and (y-q*n)%v==0:
            solution=[(x-p*n)//h,(y-q*n)//v,n]
            assert shift_result(f,solution)
            solutions.append(solution)
    assert len(solutions)==1
    assert x%h!=0 or y%v!=0
    a,b,n=solutions[0]
    negative=[a+p*period//h,b+q*period//v,n-period]
    assert shift_result(f,negative)
    assert not shift_result(f,[a,b,-n])
    assert not shift_result(f,[str(Fraction(x,h)),str(Fraction(y,v)),0])
    return {"representative":solutions[0],"alternate":negative,"period_of_third_count":period,
            "visited_residues":period,"undeclared_board_standard_residues":[x%h,y%v]}

def control():
    def multiply(z,w):
        a,b=z;c,d=w
        return a*c-b*d,a*d+b*c+b*d
    def sixth(z):
        third=multiply(multiply(z,z),z)
        return multiply(third,third)
    assert sixth((1,1))==(-27,0) and sixth((0,1))==(1,0)
    j=sixth((2,1))
    assert j==(-323,360)
    u=(-54,0)
    assert det(u,multiply(u,j))==1049760 and det(u,multiply(u,(-54,0)))==0
    return {"control_seed":u,"same_detector_minor":0,"independent_helper_minor":1049760}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("fixtures",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    fixtures=json.loads(args.fixtures.read_text(encoding="utf-8"))
    results={f["id"]: check_fixture(f) for f in fixtures}
    assert len(results)==len(fixtures)==4
    assert results["frame-A"]["absolute_minor"]==20 and results["frame-B"]["absolute_minor"]==54
    # Hand-computed witnesses, independent of the residue search.
    assert shift_result(fixtures[2],[2,4,-11]) and shift_result(fixtures[3],[4,1,-9])
    known=control()
    with args.output.open("x",encoding="utf-8") as out:
        json.dump({"fixtures":results,"w00":known},out,indent=2);out.write("\n")
    print("Verified four held-out numerical fixtures, wrong-target obstructions and W00 scalar/independent controls.")
if __name__=="__main__":
    main()
