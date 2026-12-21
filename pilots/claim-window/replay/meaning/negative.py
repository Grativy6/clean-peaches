"""Negative controls on a prepared trusted request. The main source stays untouched."""
from replay import *
def negative(tmp):
    source=(SRC/'Meaning.lean').read_text()
    checks={
        'increase':('def AddedZero (b : V) : ℝ := b 0/2 + 0','def AddedZero (b : V) : ℝ := b 0/2 + 1'),
        'rounded':('def Decimal (q : ℝ) : Prop := q = 10.125','def Decimal (q : ℝ) : Prop := q = 10.12'),
        'circular':('def WithDenial : Prop := (¬ dist','def WithDenial : Prop := (dist'),
    }
    for k,(a,b) in checks.items():
        require(source.count(a)==1,k)
        trial=tmp/'Broken.lean'
        trial.write_text(source.replace(a,b))
        try:compile_file(tmp,'Broken')
        except RuntimeError as err:
            msg=str(err)
            require('error' in msg and 'unknown module' not in msg and 'object file' not in msg,msg)
            print('Expected refusal',k,msg[:390],flush=True)
        else:raise RuntimeError('unexpected pass '+k)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='cw-incorrect-') as td:
        tmp=Path(td)
        precompile(tmp,True)
        proof(tmp)
        negative(tmp)
