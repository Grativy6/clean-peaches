"""Reassemble the self-contained reader from the checked-in interface, data and shared code."""
from pathlib import Path
import re,json,sys
ROOT = Path(__file__).resolve().parent

def read(name):
    p=(ROOT/name).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError('Outside the reader')
    return p.read_text(encoding='utf-8').strip()

def include(obj):
    if isinstance(obj,list):
        return [include(v) for v in obj]
    if not isinstance(obj,dict):
        return obj
    if set(obj)=={'$read','as'}:
        s=read(obj['$read'])
        if obj['as']=='json':
            return json.loads(s)
        if obj['as']=='text':
            return s
        raise ValueError('Unsupported reference')
    return {k:include(v) for k,v in obj.items()}

def build():
    data=include(json.loads(read('app/data.json')))
    def part(m):
        kind,k=m.groups()
        if kind=='source':
            return read(k)
        return json.dumps(data[k],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    script=re.sub(r'@@(source|data):([a-zA-Z0-9_./-]+)@@',part,read('app/reader.in'))
    if '</script' in script.lower() or '@@source:' in script or '@@data:' in script:
        raise ValueError('Unexpected script boundary')
    html=read('app/layout.html.in')
    if html.count('@@source:app/reader.in@@')!=1:
        raise ValueError('Missing reader location')
    return (html.replace('@@source:app/reader.in@@',script)+'\n').encode()

if __name__=='__main__':
    output=build()
    if sys.argv[1:]==['--check']:
        if output!=(ROOT/'index.html').read_bytes():
            raise SystemExit('The distributed reader does not match its inputs.')
        print('Reader reproduced,',len(output),'bytes')
    elif not sys.argv[1:]:
        sys.stdout.buffer.write(output)
    else:
        raise SystemExit('Use --check or redirect standard output to a new HTML file.')
