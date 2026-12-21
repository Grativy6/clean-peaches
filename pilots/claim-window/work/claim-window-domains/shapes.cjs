'use strict'
// Read exact term shapes from the very export traversed by both kernels.
const fs=require('node:fs'),path=require('node:path')
const {inspectLean,demand,sha}=require('../claim-window-requests/reader.js')
async function main(){
 const file=fs.readFileSync(process.argv[2])
 const names=['WindowBridge.lastX','WindowBridge.Meaning.AddedZero','WindowBridge.Meaning.OnPlane',
    'WindowBridge.RoomA.CircleOnly','WindowBridge.RoomA.InPlane','CollisionRing.onCircle','CollisionRing.C','CollisionRing.N','CollisionRing.R',
    'WindowBridge.Domains.Circle','WindowBridge.Domains.Plane','WindowBridge.Domains.Space']
 const calls=['WindowBridge.side_from_x','WindowBridge.smooth_iff_one','WindowBridge.same_depth']
 const targets=[...names.map(name=>({name,kind:'def'})),...calls.map(name=>({name,kind:'thm'}))]
 const obs=await inspectLean(file,targets,true)
 const bytes=fs.readFileSync(path.join(__dirname,'../claim-window-requests/PAL-v2.request.json'))
 const request=JSON.parse(bytes)
 const data={}
 for(const row of obs.rows){
   demand(row.digest,'Missing or unsupported expression '+row.name)
   const anchor=request.targets.find(t=>t.name===row.name)
   if(anchor)demand(anchor.digest===row.digest,'Request expression mismatch '+row.name)
   data[row.name]=row.digest
 }
 const old=JSON.parse(fs.readFileSync(path.join(__dirname,'../claim-window-meaning/rules.json')))
 for(const key of ['OnPlane','AddedZero'])demand(data['WindowBridge.Meaning.'+key]===old.book.rules[key],'Old rule drift')
 demand(request.lean===obs.lean&&obs.axioms.every(a=>request.allowedAxioms.includes(a)),'Wrong environment')
 process.stdout.write(JSON.stringify({base:await sha(bytes),export:obs.raw,revision:obs.lean,expressions:data}))
}
main().catch(e=>{console.error(e);process.exitCode=1})
