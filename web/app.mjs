import * as api from './api.mjs';
const $=id=>document.getElementById(id);
const el=(tag,text)=>{const e=document.createElement(tag);e.textContent=text;return e};
const state={workspace:'',id:null,doc:null,listSeq:0,detailSeq:0,busy:false};
const message=t=>{$('status').textContent=t};
async function refreshList(){
  const n=++state.listSeq,w=state.workspace,q=$('search').value;
  try{
    const rows=await api.documents(w,q);if(n!==state.listSeq)return;
    $('list').replaceChildren(...rows.map(row=>{const b=el('button',`${row.title} · ${row.pending} pending`);b.setAttribute('aria-pressed',String(row.id===state.id));b.onclick=()=>select(row.id);return b}));
  }catch(e){if(n===state.listSeq)message(e.message)}
}
async function select(id){
  const n=++state.detailSeq,w=state.workspace;state.id=id;state.doc=null;state.busy=false;render();message('');refreshList();
  if(!id)return;
  try{const d=await api.document(w,id);if(n!==state.detailSeq)return;state.doc=d;render()}
  catch(e){if(n===state.detailSeq)message(e.message)}
}
function render(){
  const panel=$('detail');panel.replaceChildren();const d=state.doc;if(!d)return;
  panel.append(el('h2',d.title),el('p',`Revision ${d.revision}`),el('h3','Original transcript'),el('pre',d.text),el('h3','Scanner findings'));
  for(const f of d.findings){
    const row=el('article','');row.append(el('p',`${f.id} · ${f.unit} [${f.start}, ${f.end}) · ${f.decision}`),el('pre',f.anchor));
    for(const decision of ['accepted','dismissed','pending']){const b=el('button',decision);b.disabled=state.busy||decision===f.decision;b.onclick=()=>save(f.id,decision);row.append(b)}panel.append(row);
  }
}
async function save(findingId,decision){
  if(state.busy||!state.doc)return;
  const n=state.detailSeq,w=state.workspace,id=state.id,revision=state.doc.revision;
  state.busy=true;render();message('');
  try{const d=await api.review(w,id,{findingId,decision,revision});if(n!==state.detailSeq)return;state.doc=d;refreshList()}
  catch(e){if(n!==state.detailSeq)return;const next=state.detailSeq+1;await select(id);if(next===state.detailSeq)message(e.status===409?'Review changed; refreshed document. Please retry.':`Could not save: ${e.message}`)}
  finally{if(n===state.detailSeq){state.busy=false;render()}}
}
$('search').oninput=refreshList;
$('workspace').onchange=()=>{state.workspace=$('workspace').value;select(null)};
async function init(){try{const ws=await api.workspaces();$('workspace').replaceChildren(...ws.map(w=>{const o=el('option',w.name);o.value=w.id;return o}));state.workspace=$('workspace').value;await refreshList()}catch(e){message(e.message)}}
init();
