'use strict'
// A deliberately small, auditable ABI. Only the exact section layout for
// one pure (f64,f64,f64) -> f64 export is accepted. No imports or custom sections.
function readStraight(bytes){
 const need=(ok,msg)=>{if(!ok)throw Error(msg||'Unsupported program. Use the single, straight-line lastX interface.') }
 need(bytes instanceof Uint8Array&&bytes.length>0&&bytes.length<=4096)
 let p=0
 function next(){need(p<bytes.length);return bytes[p++]}
 function expect(xs){for(const b of xs)need(next()===b)}
 function size(){
   const a=next()
   if(a<128)return a
   const b=next()
   need(b>0&&b<128)
   return a-128+128*b
 }
 expect([0,97,115,109,1,0,0,0,1,8,1,96,3,124,124,124,1,124,3,2,1,0,
         7,9,1,5,108,97,115,116,88,0,0,10])
 const code=size()
 need(code===bytes.length-p&&next()===1)
 const body=size()
 need(body===bytes.length-p&&next()===0)
 const ops=[],display=[]
 const names={27:'select',97:'f64.eq',98:'f64.ne',99:'f64.lt',100:'f64.gt',
    101:'f64.le',102:'f64.ge',113:'i32.and',114:'i32.or',153:'f64.abs',154:'f64.neg',
    160:'f64.add',161:'f64.sub',162:'f64.mul',163:'f64.div',166:'f64.copysign'}
 while(true){
   const op=next()
   if(op===11)break
   need(ops.length<256,'The program exceeds 256 instructions.')
   if(op===32){
      const i=next();need(i<=2)
      ops.push([op,i]);display.push('local.get '+i+'  ·  '+'xyz'[i])
   }else if(op===68){
      need(p+8<=bytes.length)
      const n=new DataView(bytes.buffer,bytes.byteOffset+p,8).getFloat64(0,true)
      need(Number.isFinite(n),'A constant is nonfinite.')
      ops.push([op,n]);display.push('f64.const '+(Object.is(n,-0)?'-0':String(n)));p+=8
   }else{
      need(Object.hasOwn(names,op),'This instruction is outside the arithmetic interface.')
      ops.push([op]);display.push(names[op])
   }
 }
 need(p===bytes.length&&WebAssembly.validate(bytes),'Malformed arithmetic module.')
 const negative=x=>x<0||Object.is(x,-0)
 function evaluate(v){
    const stack=[]
    for(const [op,k] of ops){
       let x
       if(op===32)x=v[k]
       else if(op===68)x=k
       else if(op===153)x=Math.abs(stack.pop())
       else if(op===154)x=-stack.pop()
       else if(op===27){
           const cond=stack.pop(),b=stack.pop(),a=stack.pop()
           x=cond?a:b
       }else{
           const y=stack.pop(),a=stack.pop()
           switch(op){
             case 97:x=+(a===y);break
             case 98:x=+(a!==y);break
             case 99:x=+(a<y);break
             case 100:x=+(a>y);break
             case 101:x=+(a<=y);break
             case 102:x=+(a>=y);break
             case 113:x=a&y;break
             case 114:x=a|y;break
             case 160:x=a+y;break
             case 161:x=a-y;break
             case 162:x=a*y;break
             case 163:x=a/y;break
             case 166:x=negative(y)?-Math.abs(a):Math.abs(a);break
             default:throw Error('Unsupported arithmetic.')
           }
       }
       need(Number.isFinite(x),'A nonfinite intermediate value prevents this exact replay.')
       stack.push(x)
    }
    need(stack.length===1)
    return stack[0]
 }
 return {evaluate,display}
}
if(typeof module!=='undefined')module.exports={readStraight}
