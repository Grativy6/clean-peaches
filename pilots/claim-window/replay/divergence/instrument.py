"""Observe the pinned local PAL candidate routine on a separate module copy.
This is deliberately specific to one pinned byte layout. No file input."""
from pathlib import Path
import base64,hashlib,json,struct
from native_trace import W,HERE,sha,require,keep,fixed
ORIGINAL='b12c0e24952559eaaeefa3be0e51f103db4cdce193a89221364296db2dc9feaa'
METHOD='e0d02dc7ed864b180edd8ec9ce1aab8d237ec650cc1d84969462322b0462c7be'

def number(n):
    return bytes([n]) if n<128 else bytes([128+n%128])+number(n//128)
def block(b):return number(len(b))+b
def at(b,i):
    n=0
    for k in range(5):
        x=b[i];i+=1;n|=(x&127)<<(7*k)
        if x<128:return n,i
    raise ValueError('unsupported size')
def build():
    program=json.loads(fixed(W.parent/'claim-window-runtime/programs.json','68cf75815914e5ccdbd429e8150b042f32bf2e3defac67936ab4ba1d15eddcf2'))
    raw=base64.b64decode(program['artifacts']['pal']['base64'],validate=True)
    require(sha(raw)==ORIGINAL,'expected the released PAL 0.1.0 module')
    names=['degrees','factor','radians','sine','cosine']
    for q in ['center','basisCos','basisSin','cosProduct','partial','sinProduct','velocity']:
        names+=[q+k for k in 'XYZ']
    fields=names+['useSin','useCos','sinInput','cosInput','calls']
    indices={k:v+3 for v,k in enumerate(fields)}
    get=lambda k:bytes([0x23,indices[k]])
    put=lambda k:bytes([0x24,indices[k]])
    # All offsets are boundaries in the approved 199-byte function body,
    # relative to its local declarations. An f64 write followed by a read
    # leaves the same value on the original stack.
    loc={47:0,56:1,57:2,65:3,82:4,
         89:5,110:6,133:7,96:8,117:9,72:10,103:11,124:12,43:13,
         176:14,157:15,138:16,177:17,158:18,139:19,182:20,163:21,144:22,
         183:23,164:24,145:25}
    edits={i:put(names[n])+get(names[n]) for i,n in loc.items()}
    edits[5]=get('calls')+bytes([0x41,1,0x6a])+put('calls')
    # Normal tracing leaves both switches false. In a separately labelled
    # intervention we replace a trig return at its first consumer only.
    edits[84]=b''.join(get(flag)+bytes([4,0x40])+get(v)+bytes([0x21,slot,11])
        for flag,v,slot in [('useSin','sinInput',2),('useCos','cosInput',3)])
    new=raw[:8];pos=8
    while pos<len(raw):
        k=raw[pos];n,start=at(raw,pos+1);pos=start+n
        section=raw[start:pos]
        if k==6:
            require(section[0]==3,'global layout')
            extra=b''.join(bytes.fromhex('7f 01 41 00 0b') if f in ('useSin','useCos','calls')
                           else bytes.fromhex('7c 01 44 00 00 00 00 00 00 00 00 0b') for f in fields)
            section=number(3+len(fields))+section[1:]+extra
        elif k==7:
            require(section[0]==6,'export layout')
            extra=b''.join(block(f.encode())+bytes([3,indices[f]]) for f in fields)
            section=number(6+len(fields))+section[1:]+extra
        elif k==10:
            count,p=at(section,0)
            require(count==319,'module layout')
            for j in range(92):
                begin=p
                length,a=at(section,p);p=a+length
            body=section[a:p]
            require(len(body)==199 and start+a==41617 and sha(body)==METHOD,'candidate body')
            patched=b''.join(edits.get(i,b'')+bytes([x]) for i,x in enumerate(body))
            section=section[:begin]+block(patched)+section[p:]
        new+=bytes([k])+block(section)
    return dict(original=ORIGINAL,function=91,bodyOffset=41617,body=METHOD,
      taps={names[n]:i for i,n in loc.items()},sequence=names,copy=sha(new),base64=base64.b64encode(new).decode())
if __name__=='__main__':
    d=build();keep(W/'probe.json',(json.dumps(d,separators=(',',':'))+'\n').encode())
    print(d['copy'],len(d['sequence']),'named probes')
