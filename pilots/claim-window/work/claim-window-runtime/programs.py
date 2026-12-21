"""Make the three small test binaries and extract the existing PAL 0.1.0 module verbatim."""
from pathlib import Path
import hashlib,base64,struct,json,re
W=Path(__file__).resolve().parent
PAL=W.parent/'claim-window/PAL-Workshop-0.1.0'
H=W.parents[1]/'replay/runtime'
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(b,msg):
    if not b:raise ValueError(msg)
def once(p,b):
    if p.exists():need(p.read_bytes()==b,str(p)+' differs')
    else:
        with p.open('xb') as f:f.write(b)
def word(i):
    if i<128:return bytes([i])
    return bytes([128+i%128])+word(i>>7)
def section(i,data):return bytes([i])+word(len(data))+data
def wasm(code):
    # Only (f64, f64, f64) -> f64. No imports, memory, calls or mutable state.
    body=b'\x00'+code+b'\x0b'
    return bytes.fromhex('0061736d01000000')+section(1,bytes.fromhex('0160037c7c7c017c'))+section(3,b'\x01\x00')+section(7,b'\x01\x05lastX\x00\x00')+section(10,b'\x01'+word(len(body))+body)
def examples():
    x,y,z=(bytes([32,i]) for i in range(3))
    const=lambda n:bytes([68])+struct.pack('<d',n)
    add,sub,mul,div,sign=(bytes([i]) for i in [160,161,162,163,166])
    half=x+const(2)+div
    # The extra term is 2*(x^2+y^2+z^2)-x*(2*x+2*y+z).
    held=half+const(2)+x+x+mul+y+y+mul+add+z+z+mul+add+mul+x+const(2)+x+mul+const(2)+y+mul+add+z+add+mul+sub+add
    negzero=lambda r:r+const(0)+bytes([97])+const(1)+r+sign+const(0)+bytes([99,113])
    changed=half+const(1/8)+const(0)+negzero(y)+negzero(z)+bytes([113,27])+add
    return {k:wasm(v) for k,v in [('half',half),('sign',changed),('circle',held)]}
def inputs():
    p=PAL/'release/PAL-Room-00.html'
    html=p.read_bytes()
    need(sha(html)=='02c09b3e3fcbefe460e54dc4cfc64dba4bc6155c90e26de5f1fa980fdcab213a','different PAL page')
    blob,=re.findall(rb'const binary="([0-9A-Za-z+/=]+)"',html)
    pal=base64.b64decode(blob,validate=True)
    need(sha(pal)=='b12c0e24952559eaaeefa3be0e51f103db4cdce193a89221364296db2dc9feaa','different PAL binary')
    src=(W/'BinaryCircle.lean').read_text(encoding='utf-8')
    raw=src.split('def tickets : List Ticket :=')[1].split('def velocity')[0]
    items=re.findall(r'\(\((-?\d+),(-?\d+),(-?\d+)\),(false|true),(false|true)\)',raw)
    rows=[[int(x),int(y),int(z),a=='true',b=='true'] for x,y,z,a,b in items]
    need(len(rows)==12 and len(set(tuple(r) for r in rows))==12,'row extraction')
    allbin={'pal':pal,**examples()}
    return dict(page=sha(html),source=sha((W/'BinaryCircle.lean').read_bytes()),rows=rows,
        artifacts={name:dict(sha=sha(data),size=len(data),base64=base64.b64encode(data).decode()) for name,data in allbin.items()})
if __name__=='__main__':
    doc=inputs()
    for name,entry in doc['artifacts'].items():
        if name!='pal':once(W/(name+'.wasm'),base64.b64decode(entry['base64']))
        print(name,entry['size'],entry['sha'])
    once(W/'programs.json',(json.dumps(doc,separators=(',',':'))+'\n').encode())
