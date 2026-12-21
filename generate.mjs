const n = Number(process.argv[2] ?? 10000);
if (!Number.isInteger(n) || n < 1 || n > 100000) throw new Error('n must be 1..100000');
let seed = 20261221;
function rand(max) {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return Math.floor(seed / 2**32 * max);
}
const id = i => 'C'+String(i).padStart(6,'0');
const cases = Array.from({length:n},(_,i)=>({id:id(i),effort:1+rand(1e9)}));
const links = [], queries = [];
for (let i=0;i<2*n;i++) {
  const start=(1+rand(500000))*1000;
  links.push({id:'L'+i,a:id(rand(n)),b:id(rand(n)),start,end:i%13===0?null:start+(1+rand(250000))*1000});
  queries.push({id:'Q'+i,at:(1+rand(750000))*1000,case:id(rand(n)),peer:id(rand(n))});
}
console.log(JSON.stringify({cases,links,queries}));
