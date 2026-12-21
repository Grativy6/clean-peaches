'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const home=path.resolve(__dirname,'../../work/claim-window-formulas')
const m=require(home+'/polynomial.js').makePolynomialDesk(),hash=src=>require('node:crypto').createHash('sha256').update(src).digest('hex')
const {records}=require(home+'/checked.json')
const emit=(e,d)=>process.stdout.write(JSON.stringify({detail:m.inspect(e,d),lean:m.generate(e,d)})+'\n')
for(const r of records){
    const q=m.inspect(r.formula,r.region)
    assert.equal(hash(m.generate(r.formula,r.region)),r.digest)
    assert.equal(r.batchDigest,hash(m.generate(r.formula,r.region,r.namespace)))
    assert.equal(q.coverage[r.region].status,r.outcome)
    emit(r.formula,r.region)
}
const rule=m.inspect(m.presets.cubic[1],'space')
assert.equal(rule.degree,3);assert.equal(rule.sample.length,10)
assert(rule.sample.every(x=>x.difference==='0'))
assert.deepEqual(rule.coverage.plane.witness,{xyz:['3','1','1'],expected:'3/2',got:'13/2',difference:'5'})
for(const s of ['','1.2','1/0','x/(-3)','1/(x-y)','sqrt(x)','x^5','x+z^2^2','_x','2x','x^2.0','x*x*x*x*x','x/2;','x/2\nimport Foo','x+1 -- note','1//2','x/*y','x<0','x\\u0000','0x20','2**3','</script>','x'.repeat(361),'0002','x / -3','(x+1','x y','x/01']){
 assert.throws(()=>m.inspect(s,'circle'),s)
}
assert.throws(()=>m.generate('x/2','planet'));assert.throws(()=>m.generate('x/2','space','Bad\nimport Evil'))
const probes=['-x^2 + x*x + x/2','x/2+(x-y+z)^4','(z+2*x+2*y-9)^3/7 + x/2','x/2+(x-2)*(x*2-9)*(4*x-17)*(x-4)','x/2+0^0-1','x/2 + (x+y)^2 - x^2-y^2-2*x*y','x/2+(1-y-z)*(2*(x^2+y^2+z^2)-x*(2*x+2*y+z))','x/2+(2*x+2*y+z-9)*(y+z+1)^3','x/2+(x-2)*(x*2-9)*(x-4)*(2*x-5)','x/2 - 7/11*(x-z)^2','x/2+z/999983', ' x/\n2 ']
let state=20261221
const pick=n=>{state=(Math.imul(1664525,state)+1013904223)>>>0;return state%n}
for(let i=0;i<110;i++){
 const pow=pick(5)
 const factors=Array.from({length:pow},()=> '('+(pick(13)-6)+'*x+'+pick(8)+'*y-'+pick(7)+'*z+'+pick(9)+')')
 if(!pow)factors.push(String(pick(8)-3))
 probes.push('x/2+('+factors.join('*')+')/'+(2+pick(35)))
}
for(const s of probes)for(const d of ['circle','plane','space'])emit(s,d)
console.error('PASS',records.length,'recorded cases,',probes.length*3,'additional translated inputs, rejection controls and a cubic passing ten checks.')
