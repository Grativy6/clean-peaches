'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const m=require('./polynomial.js').makePolynomialDesk()
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
function batch(out){
 let all=['import Formula\n'],list=[]
 const add=(id,input,d)=>{
   const key='Example'+list.length
   const source=m.generate(input,d,key)
   const details=m.inspect(input,d)
   all.push(source.split('\n').slice(1).join('\n'))
   list.push({id,formula:input,region:d,namespace:key,degree:details.degree,
     digest:hash(m.generate(input,d)),batchDigest:hash(source),outcome:details.coverage[d].status})
 }
 for(const [id,[label,input]] of Object.entries(m.presets))for(const d of ['circle','plane','space'])add(id,input,d)
 for(const [i,input] of ['7','x/2+z-1','x/2+(2*x+2*y+z-9)*(x^2+z)','x/2+(x-2)*(x-4)*(x-9/2)*(x-17/4)','x/2+(x-y)^2-(x^2-2*x*y+y^2)','x/2-(2*x+2*y+z-9)^2/7','0','x/2+1/3'].entries()){
   add('control'+i,input,['circle','space','plane'][i%3])
 }
 fs.writeFileSync(path.join(out,'Examples.lean'),all.join('\n'),{flag:'wx'})
 fs.writeFileSync(path.join(out,'jobs.json'),JSON.stringify(list),{flag:'wx'})
}
if(require.main===module)batch(process.argv[2])
module.exports={batch}
