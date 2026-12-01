import { readFileSync } from 'node:fs';

export type Product = {sku:string; name:string; category:string; active:boolean; priceCents:number};
export type Shop = {revision:number; products:Product[]; promotions:Record<string,unknown>[]};
export class HttpError extends Error {
  status:number; details:Record<string,unknown>;
  constructor(status:number,message:string,details:Record<string,unknown>={}) {
    super(message); this.status=status; this.details=details;
  }
}
export function loadShop():Shop {
  return JSON.parse(readFileSync(new URL('../fixtures/shop.json',import.meta.url),'utf8'));
}
export class Catalog {
  shop:Shop;
  constructor(shop:Shop=loadShop()) { this.shop=structuredClone(shop); }
  list(q='') {
    const term=q.trim().toLowerCase();
    const products=this.shop.products.filter(p=>p.active && (p.sku.toLowerCase().includes(term)||p.name.toLowerCase().includes(term)));
    return {revision:this.shop.revision,products:structuredClone(products).sort((a,b)=>a.sku<b.sku?-1:a.sku>b.sku?1:0)};
  }
  changePrice(sku:string,body:Record<string,unknown>) {
    const p=this.shop.products.find(p=>p.sku===sku&&p.active);
    if(!p) throw new HttpError(404,'Product not found');
    const {revision,priceCents}=body;
    if(typeof revision!=='number'||!Number.isInteger(revision)||revision<1||typeof priceCents!=='number'||!Number.isInteger(priceCents)||priceCents<0||priceCents>1000000) throw new HttpError(400,'Invalid price or revision');
    if(revision!==this.shop.revision) throw new HttpError(409,'Catalog changed',{revision:this.shop.revision});
    if(p.priceCents!==priceCents){p.priceCents=priceCents;this.shop.revision++;}
    return {revision:this.shop.revision,product:structuredClone(p)};
  }
}
