from fractions import Fraction as F
import hashlib,json,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def require(x,s):
    if not x:raise ValueError(s)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

EX=HERE/'example'
FILES=['ask-circle','answer-circle','ask-plane','answer-plane','add-zero','weaker',
       'ask-3cm','report-3cm','both','target','evidence','neither','recipient-open',
       'domain-open','domain-recipient']
def json_read(p):
    def fields(items):
        require(len(items)==len(dict(items)),p.name+' contains duplicate keys')
        return dict(items)
    return json.loads(p.read_bytes(),object_pairs_hook=fields)

def sample(k):
    return EX/(k+'.json')

def pin(k):
    return (EX/(k+'.sha256')).read_text().strip()

def signed_error(name,x,y,z):
    # Separate implementation of four literal formulas. All quantities are rational.
    p=2*x+2*y+z-9
    if name in ('both','target'):
        return (2*z-1)**2/(1000 if name=='both' else 900)+p*(x-y)/7
    if name=='evidence':
        return (27-8*x-2*z)*(7+2*z)/8100+F(53,4500)*(9*x/2-x*x-y*y-z*z)
    if name=='neither':
        return F(1)
    raise ValueError('not a teaching expression')

def arithmetic(d,v):
    ask=d['ask-3cm']
    require(ask['target']['xyz']==['3','1','1'] and F(ask['delta'])==F(3,100)
            and ask['model']=='band' and F(ask['eta'])==F(1,100),'different question')
    comp=d['report-3cm']
    require(comp['spec']==ask and comp['result']['request']==pin('ask-3cm'),'scope changed')
    require(comp['human']['decision']=='more' and d['recipient-open']['human']=={'decision':'open','note':''},
            'prior choice moved')
    require(d['recipient-open']['result']==comp['result'],'new reviewer changed a machine result')
    row,=comp['result']['observed']
    require(row['position']==['4','0','1'],'source input')
    low,high=map(F,row['signed'])
    m=F(row['input']['center'])
    eps=F(row['input']['radius'])
    require((low,high)==(m-eps,m+eps)==(-F(1,1000),F(1,250)),'reading bounds')
    # Evaluate all eight corners of the physical three-value interpolation.
    ends=[F(5,18)*a-F(16,9)*b+F(5,2)*s
          for a in [F(1,100),F(-1,100)] for b in [F(1,100),F(-1,100)] for s in [low,high]]
    require(list(map(F,comp['result']['interval']))==[min(ends),max(ends)]==[F(-83,3600),F(11,360)],'interval')
    require(comp['result']['status']=='mixed' and 0< F(3,100)<max(ends),'mixed result')
    print('1  Required 3/100 m at (3,1,1), with one quadratic and 1/100 m on the ring.')
    print('   Exact range ['+str(min(ends))+', '+str(max(ends))+'] m. Both a pass and a miss fit.')
    print('2  Target   Evidence   Signed error (m)')
    for name,expected in [('both',(True,True)),('target',(True,False)),('evidence',(False,True)),('neither',(False,False))]:
        r=d[name]
        require(r['request']==pin('ask-3cm') and r['formulaPin']==hashlib.sha256(r['formula'].encode()).hexdigest(),'claim link')
        require('human' not in r and 'Reviewer A' not in json.dumps(r),'review inside formula')
        matched,=[row for row in v['jobs'] if row['input']==name]
        require(matched['formula']==r['formula'] and matched['claim']==pin(name) and
               matched['request']==pin('ask-3cm') and matched['comparison']==pin('report-3cm'),'wrong job')
        # Matching a recorded file is a separate test from doing the arithmetic.
        for rec in [r['target'],*r['rows'],*r['probes']]+([r['region']['witness']] if 'witness' in r['region'] else []):
            point=tuple(map(F,rec['xyz']))
            require(signed_error(name,*point)==F(rec['error'])==F(rec['got'])-F(rec['expected'])
                    and F(rec['expected'])==point[0]/2,name+' values')
        require(r['target']['xyz']==ask['target']['xyz'],'target input changed')
        require(r['rows'][0]['xyz']==row['position'],'reading location changed')
        value=F(r['target']['error'])
        hit=abs(value)<=F(3,100)
        inside=low<=F(r['rows'][0]['error'])<=high
        require(hit==r['atTarget']==matched['target'] and inside==r['fitsRows'],'wrong comparison')
        if 'witness' in r['region']:
            b=r['region']['witness']
            x,y,z=map(F,b['xyz'])
            require(2*x+2*y+z==9 and (4*x-13)**2+(4*y-4)**2+(4*z-2)**2==45,'miss outside ring')
            require(abs(F(b['error']))>F(1,100),'unearned witness')
        require((hit,r['admissible']=='holds')==expected and r['admissible']==matched['evidence'],name+' wrong outcome')
        require(all('WindowBridge.'+matched['namespace']+'.'+t in v['proof']['names'] for t in ('target','evidence')),'missing theorem')
        print(f'   {str(hit):8} {r["admissible"]:10} {str(value):10} {name}')
    require(signed_error('both',F(1),F(0),F(0))-F(1,1000)==-1,'off-plane control')
    c,a=d['answer-circle'],d['answer-plane']
    require(c['checked']['delivery']==a['checked']['delivery'] and
            c['checked']['result']=='covered' and a['checked']['result']=='counterexample','same file')
    require(d['ask-plane']['previous']==pin('ask-circle') and
            a['checked']['transformation']['witness']['b']==[4,0,1],'revision chain')
    require(d['add-zero']['checked']['result']=='covered' and d['weaker']['checked']['result']=='review','rewrite')
    require(d['domain-open']['checked']==d['domain-recipient']['checked']==c['checked'],'same comparison')
    require([d[k]['human']['review'] for k in ['answer-circle','domain-open','domain-recipient']]==
            ['use','undecided','decline'],'decision independence')
    print('3  Same file on the circle and plane. Add zero covered. Weaker claim flagged.')
    print('4  Earlier use, open and decline choices preserve the same machine comparison.')

def verify_node(folder,d):
    def call(tool,names,rc):
        cmd=['node',folder/'work'/tool,'verify']
        for name in names:cmd.extend([sample(name),pin(name)])
        r=subprocess.run(cmd,capture_output=True,timeout=40)
        require(r.returncode==rc,'unexpected verification '+str(names)+' '+r.stderr.decode()[:320])
        return json.loads(r.stdout)
    for k in ['answer-circle','answer-plane','add-zero','weaker','domain-open','domain-recipient']:
        a='ask-circle' if k in ('answer-circle','domain-open','domain-recipient') else 'ask-plane'
        q=call('claim-window-domains/domain.cjs',[a,k],0 if k not in ['answer-plane','weaker'] else 2)
        require(q['report']==d[k]['checked'] and q['human']==d[k]['human'],'domain mismatch')
    for k in ['report-3cm','recipient-open']:
        r=call('claim-window-tolerance/reader.cjs',['ask-3cm',k],2)
        require(r['result']==d[k]['result'] and r['human']==d[k]['human'],'receipt mismatch')
        for c in ['both','target','evidence','neither']:
            out=call('claim-window-candidate/inspect.cjs',['ask-3cm',k,c],0 if c=='both' else 2)
            require(out==d[c],'candidate mismatch')
    print('PASS 16 fresh verifications from the included terminal readers.')

def main():
    v=json_read(HERE/'verification.json')
    for k in FILES:
        require(digest(sample(k))==pin(k)==v['inputs'][k],k+' differs')
    require(digest(HERE/'Four.lean')==v['proof']['source'],'proof source drift')
    require(len(v['proof']['names'])==len(v['proof']['axioms'])==39,'proof inventory')
    d={k:json_read(sample(k)) for k in FILES}
    arithmetic(d,v)
    if '--node' in sys.argv:verify_node(HERE.parent,d)
    print('This command checks the data and selected arithmetic. Use replay.py for a fresh kernel run.')

if __name__=='__main__':main()
