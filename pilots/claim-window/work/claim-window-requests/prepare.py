from pathlib import Path
import subprocess, tempfile, json, os, shutil, hashlib, sys
HERE = Path(__file__).resolve().parent
ORDER = ['Front','Projection','Still','CollisionRing','WindowBridge']
def run(folder, *cmd, output=None):
    env = dict(os.environ)
    env['LEAN_PATH'] = os.pathsep.join([str(folder)] + [str(Path(p).resolve()) for p in env.get('LEAN_PATH','').split(os.pathsep) if p])
    proc = subprocess.run(cmd, cwd=folder, env=env, stdout=output or subprocess.PIPE, stderr=subprocess.PIPE, timeout=240)
    if proc.returncode:
        raise RuntimeError(f'{cmd[0]} exited {proc.returncode}\n'+ ((proc.stdout or b'') + proc.stderr).decode('utf-8',errors='replace')[-2100:])
    return (proc.stdout or b'').decode('utf-8')
def compile_file(folder, name):
    run(folder, 'lean','-j2','-DautoImplicit=false','-DwarningAsError=true','-o',name+'.olean',name+'.lean')
def emit(folder, names, path):
    with path.open('wb') as out:
        run(folder,'leanexport','WindowBridge','Projection','Still','--',*names,output=out)
def export_spec(folder, path):
    catalog=json.loads((HERE/'catalog.json').read_text(encoding='utf-8'))
    for unit in ORDER:
        shutil.copyfile(HERE/'request'/(unit+'.lean'),folder/(unit+'.lean'))
        compile_file(folder,unit)
    emit(folder,[entry['name'] for entry in catalog],path)

if __name__=='__main__':
    # Rebuild from the five trusted files only. Never load the prospective answer.
    with tempfile.TemporaryDirectory(prefix='cw-ask-') as tmp:
        folder=Path(tmp)
        spec=folder/'ask.ndjson'
        export_spec(folder,spec)
        raw=subprocess.check_output(['node',HERE/'guard.cjs','freeze',spec],cwd=folder,timeout=150)
        pin=hashlib.sha256(raw).hexdigest()
        if raw!=(HERE/'PAL-v2.request.json').read_bytes():
            raise ValueError('Regenerated request differs from the frozen version. Save any revision separately.')
        print('Reconstructed all 55 goals and 24 definitions from the requester files alone.',pin)
