import {request} from './api.js';
import {basketRows,money} from './basket.js';
const $=id=>document.getElementById(id);
const state={revision:0,products:[],quantities:new Map()};let loadId=0;
function cell(row,text){const td=row.insertCell();td.textContent=text;return td;}
function button(label,action){const b=document.createElement('button');b.textContent=label;b.onclick=action;return b;}
function render(){
  $('revision').textContent=`Catalog revision ${state.revision}`;
  const q=$('search').value.trim().toLowerCase();$('products').replaceChildren();
  for(const p of state.products.filter(p=>p.name.toLowerCase().includes(q)||p.sku.toLowerCase().includes(q))){
    const tr=$('products').insertRow();cell(tr,`${p.sku} — ${p.name}`);
    const price=document.createElement('input');price.type='number';price.min=0;price.max=1000000;price.value=p.priceCents;tr.insertCell().append(price);
    const actions=tr.insertCell();actions.append(button('Save price',()=>savePrice(p.sku,price.value)),button('Add',()=>{state.quantities.set(p.sku,Math.min(99,(state.quantities.get(p.sku)||0)+1));render();}));
  }
  const rows=basketRows(state.quantities,state.products);$('basket').replaceChildren();
  for(const item of rows){const tr=$('basket').insertRow();cell(tr,item.name+(item.available?'':' (unavailable)'));const input=document.createElement('input');input.type='number';input.min=0;input.max=99;input.value=item.qty;input.onchange=()=>{const n=Number(input.value);if(Number.isInteger(n)&&n>=0&&n<=99){if(n)state.quantities.set(item.sku,n);else state.quantities.delete(item.sku);}render();};tr.insertCell().append(input,button('Remove',()=>{state.quantities.delete(item.sku);render();}));cell(tr,money(item.total));if(!item.available)tr.className='missing';}
  $('subtotal').textContent='List-price subtotal: '+(rows.some(r=>!r.available)?'Unavailable':money(rows.reduce((sum,r)=>sum+r.total,0)));
}
async function reload(){const id=++loadId;try{const data=await request('/api/products');if(id!==loadId)return;state.products=data.products;state.revision=data.revision;render();}catch(e){if(id===loadId)$('status').textContent=e.message;}}
async function savePrice(sku,raw){if(raw.trim()===''){$('status').textContent='Enter a price';return;}try{await request(`/api/products/${encodeURIComponent(sku)}/price`,'PATCH',{revision:state.revision,priceCents:Number(raw)});$('status').textContent='Price saved';await reload();}catch(e){$('status').textContent=e.message;if(e.status===409)await reload();}}
$('search').oninput=render;$('reload').onclick=reload;reload();
