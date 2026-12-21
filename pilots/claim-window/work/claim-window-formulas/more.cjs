'use strict'
const fs=require('node:fs'),path=require('node:path'),hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const m=require('./polynomial.js').makePolynomialDesk()
const examples={
 seventh:'x/2+y*(y-1)*(x+y-4*z)',
 ninth:'x/2+y*(y-1)*(x+y-4*z)*(4*x-13)'
}
function make(dir){
 let blocks=['import Formula\nimport Ninth\n'],list=[]
 for(const [id,input] of Object.entries(examples))for(const d of ['circle','plane','space']){
    const key='Example'+(35+list.length),source=m.generate(input,d,key),t=m.inspect(input,d)
    blocks.push(source.split('\n').slice(1).join('\n'))
    list.push({id,formula:input,region:d,namespace:key,degree:t.degree,digest:hash(m.generate(input,d)),batchDigest:hash(source),outcome:t.coverage[d].status})
 }
 const end=fs.readFileSync(path.join(__dirname,'AliasProof.lean'),'utf8')
 // Include this pair of supplementary shape identifications in the same replay.
 const merged=blocks.join('\n')+'\n'+end
 fs.writeFileSync(path.join(dir,'More.lean'),merged,{flag:'wx'})
 fs.writeFileSync(path.join(dir,'jobs.json'),JSON.stringify(list),{flag:'wx'})
}
if(require.main===module)make(process.argv[2])
module.exports={examples}
