"""A second implementation of the public audit, using only Python 3.10+.

  python -B verify.py claim-window.json
  python -B verify.py claim-window.json --item S6 --file evidence.bin --opening PRIVATE-opening.txt

The opening is read from a local file. It is never printed. This is an
unsigned consistency check. It cannot authenticate a speaker or a document.
"""
import argparse
import hashlib
import json
import re
import sys
from itertools import combinations
from pathlib import Path

LIMIT=2*1024*1024
TYPES={'report','check','opinion','proposal','private','gap'}
ANSWERS={'yes','no','open'}
HEX=re.compile('[a-f0-9]{64}')


def need(test, message):
    if not test:
        raise ValueError(message)


def no_duplicates(items):
    d=dict(items)
    need(len(items)==len(d),'Duplicate JSON keys')
    return d


def text(s,n,required=False):
    return (isinstance(s,str) and len(s.encode('utf-16-le'))<=2*n and
            not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u202a-\u202e\u2066-\u2069]',s) and
            (not required or bool(s.strip())))


def validate(d):
    need(isinstance(d,dict) and set(d)=={'question','alternative','change','decision','records'},'Invalid public case')
    need(text(d['question'],420,True) and all(text(d[k],1200) for k in ('alternative','change','decision')),'Invalid public text')
    rows=d['records']
    need(isinstance(rows,list) and len(rows)<=32,'Expected 0–32 entries')
    ids=set()
    for r in rows:
        need(isinstance(r,dict) and set(r)=={'id','title','kind','answer','note','limit','parents','seal'},'Invalid entry')
        key=r['id']
        need(isinstance(key,str) and re.fullmatch('S([1-9]|[12][0-9]|3[0-2])',key) and key not in ids,'Invalid or duplicate ID')
        ids.add(key)
        need(text(r['title'],100,True) and text(r['note'],1600,True) and text(r['limit'],600),'Invalid entry text')
        need(r['kind'] in TYPES and r['answer'] in (ANSWERS if r['kind'] in ('report','check') else {'none'}),'Invalid entry role')
        need(r['seal']=='' or r['kind']=='private' and HEX.fullmatch(r['seal']),'Invalid commitment')
        links=r['parents']
        need(isinstance(links,list) and len(links)==len(set(links))<=8,'Invalid parents')
        need(not links or r['kind'] in ('report','opinion','proposal'),'Invalid citations on a root')
    need(all(set(r['parents'])<=ids for r in rows),'Undefined entry ID')


def inspect(d):
    validate(d)
    by_id={r['id']:r for r in d['records']}
    def trace(key):
        first=by_id[key]
        trail={'visited':[],'roots':[],'gaps':[],'blocked':[],'loops':[],'changes':[]}
        todo=[(key,())]
        while todo:
            item,prev=todo.pop()
            if item in prev:
                loop=' → '.join((*prev[prev.index(item):],item))
                if loop not in trail['loops']:trail['loops'].append(loop)
                continue
            if item in trail['visited']:continue
            trail['visited'].append(item)
            r=by_id[item]
            if r['kind']=='check':trail['roots'].append(item)
            if r['kind'] in ('private','gap') or (r['kind']=='report' and not r['parents']):trail['gaps'].append(item)
            if r['kind'] in ('proposal','opinion'):trail['blocked'].append(item)
            if r['answer']!='none' and r['answer']!=first['answer']:trail['changes'].append(item)
            todo.extend((v,prev+(item,)) for v in reversed(r['parents']))
        trail['aligned']=bool(trail['roots'] and first['answer'] in ('yes','no') and
                              not any(trail[f] for f in ('gaps','loops','changes','blocked')))
        return trail
    paths={i:trace(i) for i in by_id}
    # Independent comparison by set intersection. Uncited context
    # is a missing end for the raw checker. It never counts as a check.
    pairs={'shared':0,'open':0,'distinct':0,'matching_paths':0}
    for a,b in combinations((i for i,r in by_id.items() if r['kind'] in ('report','check')),2):
        x,y=paths[a],paths[b]
        unresolved=any(v['loops'] or any(by_id[k]['kind']!='check' and not by_id[k]['parents'] for k in v['visited']) for v in [x,y])
        overlap='shared' if set(x['visited']).intersection(y['visited']) else 'open' if unresolved else 'distinct'
        pairs[overlap]+=1
        if overlap=='distinct' and x['aligned'] and y['aligned'] and by_id[a]['answer']==by_id[b]['answer']:
            pairs['matching_paths']+=1
    checks=[i for i,r in by_id.items() if r['kind']=='check']
    def group(ans):
        return [i for i in checks if by_id[i]['answer']==ans]
    return {'originals':checks,'supports':group('yes'),'challenges':group('no'),'inconclusive':group('open'),
            'withheld':[i for i,r in by_id.items() if r['kind']=='private'],
            'open_paths':[i for i,v in paths.items() if v['gaps'] or v['loops']],
            'changed':[i for i,r in by_id.items() if r['kind']=='report' and paths[i]['changes']],
            'pairs':pairs,'paths':paths}


def canonical(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def load(raw):
    need(len(raw)<=LIMIT,'Record exceeds 2 MiB')
    x=json.loads(raw.decode('utf8'),object_pairs_hook=no_duplicates)
    need(isinstance(x,dict) and set(x)=={'format','case','audit'} and x['format']=='peaches.claim-window.v1','Wrong record format')
    report=inspect(x['case'])
    need(canonical(report)==canonical(x['audit']),'Stored audit does not match the declared case')
    return x['case'],report


def check_file(d,key,file,opening):
    r=next((x for x in d['records'] if x['id']==key),None)
    need(r and r['kind']=='private' and r['seal'],'No commitment for this entry')
    with opening.open('rb') as stream:
        private=stream.read(513)
    need(len(private)<=512,'Invalid opening')
    salt=private.decode('ascii').strip().lower()
    need(HEX.fullmatch(salt),'Invalid opening')
    data=['peaches.file-opening.v1',d['question'],key,r['title'],r['note'],r['limit']]
    h=hashlib.sha256(canonical(data).encode('utf8')+b'\0'+bytes.fromhex(salt))
    with file.open('rb') as stream:
        n=0
        while block:=stream.read(65536):
            n+=len(block)
            need(n<=16*1024*1024,'File exceeds 16 MiB')
            h.update(block)
    return h.hexdigest()==r['seal']


def main():
    p=argparse.ArgumentParser(description='Recompute a Claim Window audit. Optionally compare a private opening.')
    p.add_argument('receipt',type=Path)
    p.add_argument('--expect',help='Separately saved exact file SHA-256')
    p.add_argument('--item')
    p.add_argument('--file',type=Path)
    p.add_argument('--opening',type=Path)
    args=p.parse_args()
    with args.receipt.open('rb') as fp:
        data=fp.read(LIMIT+1)
        d,a=load(data)
    pin=hashlib.sha256(data).hexdigest()
    if args.expect:need(args.expect.lower()==pin,'Public file fingerprint mismatch')
    print('Public record SHA-256',pin)
    print('Public calculation matches. Authorship and truth are unverified.')
    for k in ['originals','supports','challenges','inconclusive','withheld','open_paths','changed','pairs']:
        print(k,json.dumps(a[k]))
    if any(v is not None for v in [args.item,args.file,args.opening]):
        need(args.item and args.file and args.opening,'Use --item, --file and --opening together.')
        need(check_file(d,args.item,args.file,args.opening),'Private comparison did not match')
        print('Private bytes match this opening and saved commitment. Content and date are unverified.')


if __name__=='__main__':
    try:
        main()
    except (OSError,TypeError,UnicodeError,ValueError,RecursionError) as exc:
        print('Cannot verify:',str(exc) if type(exc) is ValueError else 'Invalid or inaccessible input.',file=sys.stderr)
        sys.exit(1)
