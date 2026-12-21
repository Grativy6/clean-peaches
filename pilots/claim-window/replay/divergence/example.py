"""Produce the example from a fresh execution and recheck the receipt."""
from native_trace import W,HERE,keep,require,sha,subprocess
d=HERE.parent/'domains'
args=[d/'circle.request.json',(d/'circle.request.sha256').read_text().strip(),'@pal']
def run(op,*paths):
    return subprocess.run(['node',W/'diagnose.cjs',op,*args,*paths],capture_output=True,check=True,timeout=45)
val=run('run')
key=val.stderr.decode().splitlines()[0]
require(sha(val.stdout)==key,'different calculation')
keep(HERE/'trace.json',val.stdout);keep(HERE/'trace.sha256',(key+'\n').encode())
require(run('verify',HERE/'trace.json',key).stderr==val.stderr,'replay')
print('PASS repeat',val.stderr.decode().strip())
