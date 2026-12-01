export function basketRows(quantities,products){
  const map=new Map(products.map(p=>[p.sku,p]));
  return [...quantities.entries()].sort(([a],[b])=>a<b?-1:a>b?1:0).map(([sku,qty])=>{
    const p=map.get(sku);return {sku,qty,name:p?.name||sku,available:!!p,total:p?p.priceCents*qty:null};
  });
}
export function money(cents){return cents===null?'Unavailable':`$${(cents/100).toFixed(2)}`;}
