"""Observe two scratch builds of the same pinned PAL model and the original baseline."""
from pathlib import Path
import hashlib,subprocess,shutil,json,tempfile
HERE=Path(__file__).resolve().parent
W=HERE.parents[1]/'work/claim-window-divergence'
SRC=W.parent/'claim-window/PAL-Workshop-0.1.0/src/model.rs'
A=HERE.parent/'runtime'
def sha(b):return hashlib.sha256(b).hexdigest()
def require(x,s):
    if not x:raise ValueError(s)
def keep(p,b):
    if p.exists():require(p.read_bytes()==b,str(p)+' differs')
    else:
        with p.open('xb') as f:f.write(b)
def fixed(f,pin):
    b=f.read_bytes()
    require(sha(b)==pin,f.name+' changed')
    return b
def input_data():
    r=fixed(A/'circle-pal.json','806cdd41046079dc65405998047f659cb993843a2c5cde6ae8ecd2fa993e6457')
    d=fixed(A/'native.json','bdf86ed15157acbc74ff6d11c4267c9cea26fdf7be57892359d4a2642b4687b0')
    p=json.loads((A/'circle-half.json').read_bytes())
    return json.loads(r)['rows'],json.loads(d),p['rows'][:12]

# The already-rounded vectors also enter the transcript. No value is inferred
# by subtracting two nearly equal final answers.
LOGGED="""        let rad = deg.to_radians();
        let (s, t) = rad.sin_cos();
        let xt = x * t;
        let plus = c + xt;
        let ys = y * s;
        let candidate = plus + ys;
        let mut line=String::new();
        let mut add = |n: f64| line.push_str(&format!("{:016x} ", n.to_bits()));
        for n in [deg, std::f64::consts::PI / 180., rad, s, t] {add(n);}
        for v in [c,x,y,xt,plus,ys,candidate] {
            for n in v.arr() {add(n);}
        }
        eprintln!("{}",line.trim_end());
        candidate"""
def collect():
    pal,old,points=input_data()
    source=fixed(SRC,old['solver'])
    driver=fixed(A/'probe.rs',old['driver'])
    labels=[o['label'] for o in pal]
    inputs=['row '+' '.join(r['input']) for r in points]+labels
    request=('\n'.join(inputs)+'\n').encode()
    with tempfile.TemporaryDirectory(prefix='cw-first-step-') as td:
        tmp=Path(td)
        def call(args,stdin=None):
            p=subprocess.run(args,cwd=tmp,input=stdin,capture_output=True,timeout=95)
            if p.returncode:raise RuntimeError(p.stderr[-1200:].decode())
            return p
        def compile_one(name,extra):
            call(['rustc','--edition=2021','-Dwarnings','-O','probe.rs','-o',name,*extra])
            b=sha((tmp/name).read_bytes())
            return b,call([tmp/name],request)
        keep(tmp/'model.rs',source);keep(tmp/'probe.rs',driver)
        compiler=call(['rustc','-Vv']).stdout.decode().strip()
        base,clean=compile_one('probe',[])
        require(base==old['native'] and sha(clean.stdout)==old['output'],'Not the retained native build or outputs')
        # Trace 1 keeps the Rust input intact and observes the one fused call.
        shutil.copyfile(HERE/'capture.c',tmp/'capture.c')
        call(['gcc','-O2','-c','capture.c','-o','capture.o'])
        wrap,logged=compile_one('fused',['-C','link-arg=capture.o','-C','link-arg=-Wl,--wrap=sincos'])
        require(logged.stdout==clean.stdout,'observing the trig call changed the output')
        # Trace 2 exposes the common source stages for comparison.
        oldbody='        let (s, t) = deg.to_radians().sin_cos();\n        c + x * t + y * s'
        text=source.decode()
        require(text.count(oldbody)==1,'candidate method changed')
        (tmp/'model.rs').write_text(text.replace(oldbody,LOGGED))
        detail,full=compile_one('stages',[])
        require(full.stdout==clean.stdout,'displaying intermediate values changed the output')
        turns=[law for law in labels if law.startswith('turn:')]
        # The optimized build also called sincos on non-turns. Isolate the requests
        # whose law actually uses the result. The other calls are not evidence.
        active=call([tmp/'fused'],('\n'.join(turns)+'\n').encode())
        require(active.stdout.splitlines()==[b for k,b in zip(labels,clean.stdout.splitlines()[12:],strict=True) if k.startswith('turn:')],'active outputs')
        fused=active.stderr.decode().splitlines()
        stages=full.stderr.decode().splitlines()
        require(len(fused)==len(stages)==362,'call count')
        expected={r['law']:r['native'] for r in old['differences']}
        out=[]
        n=0
        for a,line in zip(pal,clean.stdout.decode().splitlines()[12:],strict=True):
            actual=line.split();law=a['label']
            require(actual==expected.get(law,a['input']+[a['output']]),law+' baseline')
            if law.startswith('turn:'):
                v=stages[n].split()
                require(v[2:5]==fused[n].split(),law+' fused disagreement')
                require(len(v)==26 and v[-3:]==actual[:3],law+' candidate output')
                n+=1
                out.append(dict(law=law,values=v,end=actual))
            else:out.append(dict(law=law,values=None,end=actual))
        return dict(format='pal-native-stages/1',compiler=compiler,
          libc=call(['getconf','GNU_LIBC_VERSION']).stdout.decode().strip(),source=old['solver'],
          native=base,fused=wrap,instrumented=detail,raw=sha(clean.stdout),
          callsAll=len(logged.stderr.splitlines()),trace=sha(active.stderr),stages=sha(full.stderr),rows=out)
if __name__=='__main__':
    v=collect()
    keep(W/'native-stages.json',(json.dumps(v,separators=(',',':'))+'\n').encode())
    print('PASS native, fused-call and stage builds agree on 365 runs and 12 drift tests')
    print('PASS 362 radian arguments and 724 trig results agree across both observation methods')
    print('original',v['native'],'fused call',v['trace'],'stages',v['stages'])
