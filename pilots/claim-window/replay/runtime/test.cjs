'use strict'
const {desk,live,api,record}=require('../../work/claim-window-runtime/run.cjs')
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const pal=path.resolve(__dirname,'../../work/claim-window/PAL-Workshop-0.1.0/release/PAL-Room-00.html')
const sha=buf=>api.sha(Buffer.from(buf))
async function main(){
 const h=await desk.seal('circle','Only this collision. Keep this purpose private.')
 const plane=await desk.seal('plane',h.spec.purpose,h.id)
 const half=live.builtIn('half'),sign=live.builtIn('sign'),circle=live.builtIn('circle')
 const good=await live.execute(h,half),bad=await live.execute(h,sign),more=await live.execute(plane,circle)
 assert.equal(good.body.status,'covered');assert.equal(bad.body.status,'counterexample')
 assert.equal(bad.body.totals.fail,1);assert.equal(bad.body.rows[11].difference,'1/8')
 assert.equal(bad.body.rows[7].input[1],'0000000000000000')
 assert.equal(bad.body.rows[11].input[1],'8000000000000000')
 assert.equal(more.body.status,'counterexample');assert.equal(more.body.rows[12].difference,'-2')
 assert.equal(more.body.rows[13].expected,'1/'+(1n<<1075n))
 assert.equal(more.body.rows[13].plane,true)
 assert(!good.raw.includes(h.spec.purpose))
 await live.verify(h,sign,bad.raw,bad.pin)
 await assert.rejects(live.verify(h,half,bad.raw,bad.pin),/different program/)
 await assert.rejects(live.verify(plane,half,good.raw,good.pin),/different request/)
 await assert.rejects(live.verify(h,half,good.raw,bad.pin),/fingerprint/)
 await assert.rejects(live.execute({...h,spec:{...h.spec,domain:'space'}},half))
 for(const edit of [o=>o.rows.pop(),o=>o.rows[11].output=o.rows[7].output,o=>o.rows[11].input[1]=o.rows[7].input[1],
                     o=>o.status='covered',o=>o.totals.fail=0,o=>o.identity.binary='0'.repeat(64),o=>o.rule='1'.repeat(64)]){
   const alt=JSON.parse(bad.raw);edit(alt)
   const msg=api.asJson(alt)
   await assert.rejects(live.verify(h,sign,msg,await sha(msg)),/did not reproduce/)
 }
 // Same real answers and all the same response words, different program.
 const alternate=half.slice()
 const view=new DataView(alternate.buffer)
 view.setFloat64(alternate.length-10,0.5,true);alternate[alternate.length-2]=162
 const alias=await live.execute(h,alternate)
 assert.equal(alias.body.identity.key,'user')
 assert.deepEqual(alias.body.rows,good.body.rows)
 await assert.rejects(live.verify(h,alternate,good.raw,good.pin),/different program/)
 for(const m of [new Uint8Array(0),half.slice(1),new Uint8Array(700000),Uint8Array.from([...half,0])]){
    await assert.rejects(live.execute(h,m))
 }
 for(const op of [0,2,3,4,16,17,36,40,64,253,255]){
    const a=half.slice();a[a.length-2]=op;await assert.rejects(live.execute(h,a))
 }
 const zero=half.slice();new DataView(zero.buffer).setFloat64(zero.length-10,0,true)
 await assert.rejects(live.execute(h,zero),/nonfinite/)
 const badC=half.slice();new DataView(badC.buffer).setFloat64(badC.length-10,NaN,true)
 await assert.rejects(live.execute(h,badC),/nonfinite/)
 console.log('PASS 12 signed inputs, altered verdicts and bits, wrong request, byte substitution despite equal results, nonfinite and unsupported programs')
 const page=fs.readFileSync(pal)
 const real=await live.execute(h,page)
 assert.equal(real.body.identity.selected,record.programs.page)
 assert.equal(real.body.identity.binary,record.programs.artifacts.pal.sha)
 assert.equal(real.body.totals.geometric,5);assert.equal(real.body.totals.considered,6)
 assert.equal(real.body.status,'observed');assert.equal(real.body.rows.length,365)
 assert.equal(real.body.rows[22].label,'turn:17')
 assert.equal(real.body.rows[22].planeGap,'-1/4503599627370496')
 assert(real.body.rows.every(r=>r.equal))
 assert.deepEqual(real.body.totals.angleSweep,{total:360,floatCircle:206,exactCircle:2,matching:360})
 assert(real.body.rows[1].equal&&!real.body.rows[1].smooth)
 await live.verify(h,page,real.raw,real.pin)
 await assert.rejects(live.verify(h,live.builtIn('pal'),real.raw,real.pin),/different program bytes/)
 const changed=page.slice();changed[0]^=1
 await assert.rejects(live.execute(h,changed),/Different room/)
 console.log('PASS original PAL container, 1095 ABI queries, second execution, 17 degree residual, altered container, math versus contact')
}
main().catch(e=>{console.error(e);process.exitCode=1})
