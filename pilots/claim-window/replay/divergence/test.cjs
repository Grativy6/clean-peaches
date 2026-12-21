'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const {engine,desk,api,live,meta,traceTurns}=require('../../work/claim-window-divergence/diagnose.cjs')
const expected=JSON.parse(fs.readFileSync(path.join(__dirname,'../runtime/native.json')))
const hash=s=>api.sha(Buffer.from(s))
async function main(){
 const q=await desk.seal('circle','A private use')
 const run=await live.execute(q,live.builtIn('pal'))
 const got=await engine.diagnose(run)
 A.deepEqual(got.body.summary,{traced:362,controls:3,splits:21,sine:10,cosine:11,visible:16,position:1,closerRoomDegrees:12,closerNativeRadians:21})
 A(!got.raw.includes('A private use'))
 const d=got.body.differences
 A.deepEqual(d.filter(r=>r.visible.length).map(r=>r.law),expected.differences.map(o=>o.law))
 A.deepEqual(d.filter(r=>!r.visible.length).map(r=>r.law),[55,58,63,117,332].map(v=>'turn:'+v))
 A.deepEqual(d.filter(r=>r.visible.includes(3)).map(r=>r.law),['turn:328'])
 A.deepEqual(got.body.sharedExceptions.map(o=>o.law),['turn:297','turn:351'])
 for(const s of d){
   const step=s.step==='sine'?0:1
   A.deepEqual(s.interventions[step],s.finalNative)
   A.deepEqual(s.interventions[1-step],s.finalRoom)
   A.deepEqual(s.interventions[2],s.finalNative)
   const gap=BigInt('0x'+s.room)-BigInt('0x'+s.native)
   A(gap===1n||gap===-1n)
 }
 A.equal((await engine.replay(run,got.raw,got.pin)).raw,got.raw)
 await A.rejects(engine.replay(run,got.raw,'0'.repeat(64)),/fingerprint/)
 const other=await live.execute(await desk.seal('space'),live.builtIn('pal'))
 await A.rejects(engine.replay(other,got.raw,got.pin),/same request/)
 await A.rejects(engine.diagnose(await live.execute(q,live.builtIn('half'))),/full room/)
 const fake=JSON.parse(got.raw)
 fake.differences[0].step='cosine'
 await A.rejects(engine.replay(run,api.asJson(fake),await hash(api.asJson(fake))),/does not reproduce/)
 const changed=structuredClone(run)
 changed.body.rows[4].responses[1]='0'.repeat(64)
 changed.pin=await hash(api.asJson(changed.body))
 await A.rejects(engine.diagnose(changed),/Original responses/)
 const replacement=structuredClone(meta)
 replacement.native.rows[3].values[2]='0000000000000000'
 await A.rejects(traceTurns(replacement,api).diagnose(run),/earlier input/)
 const fabricated=structuredClone(meta)
 fabricated.bounds[0].nearest='room'
 await A.rejects(traceTurns(fabricated,api).diagnose(run),/evidence differs/)
 const swapped=structuredClone(meta)
 swapped.probe.copy='0'.repeat(64)
 await A.rejects(traceTurns(swapped,api).diagnose(run),/Different diagnostic/)
 console.log('PASS all prior differences, hidden cases, paired angle, 63 swaps, fresh replay and scope separation')
 console.log('PASS changed response, input, fingerprint, forged comparison, altered reference, wrong probe and unsupported program')
}
main().catch(e=>{console.error(e);process.exitCode=1})
