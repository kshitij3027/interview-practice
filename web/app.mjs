import {request} from './api.mjs';
const $ = id => document.getElementById(id);
const state = {site:'', id:null, detail:null, listSeq:0, detailSeq:0, saving:false, dirty:false};
const message = text => { $('message').textContent = text; };
function clearDetail() {
  state.detailSeq++; state.id=null; state.detail=null; state.dirty=false; $('detail').hidden=true;
}
async function loadList() {
  const site=state.site, seq=++state.listSeq;
  try {
    const rows=await request('/api/records',{site,q:$('q').value});
    if (seq!==state.listSeq || site!==state.site) return;
    $('records').replaceChildren(...rows.map(row=>{
      const li=document.createElement('li'), button=document.createElement('button');
      button.textContent=`${row.id} — ${row.asset} (${row.condition})`;
      button.onclick=()=>openRecord(row.id); li.append(button); return li;
    }));
  } catch(e) { if(seq===state.listSeq) message(e.message); }
}
function renderDetail(record) {
  const current=record.history.at(-1); state.detail=record; state.dirty=false;
  $('title').textContent=`${record.id} — ${record.asset}`;
  $('revision').textContent=`Revision ${current.revision}`;
  $('condition').value=current.condition; $('note').value=current.note;
  $('clearance').value=current.clearanceMm??'';
  $('history').textContent=JSON.stringify(record.history,null,2); $('detail').hidden=false;
}
async function openRecord(id, force=false) {
  if (state.dirty && !force && !confirm('Discard unsaved online edit?')) return;
  const site=state.site, seq=++state.detailSeq; state.id=id;
  state.detail=null; state.dirty=false; $('detail').hidden=true;
  try {
    const record=await request('/api/detail',{site,id});
    if(seq===state.detailSeq && site===state.site) renderDetail(record);
  } catch(e) { if(seq===state.detailSeq) message(e.message); }
}
$('edit').addEventListener('input',()=>{state.dirty=true;});
$('edit').onsubmit=async e=>{
  e.preventDefault(); if(state.saving || !state.detail) return;
  const site=state.site,id=state.detail.id,seq=state.detailSeq, revision=state.detail.history.at(-1).revision;
  const changes={condition:$('condition').value,note:$('note').value,clearanceMm:$('clearance').value===''?null:Number($('clearance').value)};
  state.saving=true;
  const controls=[...$('edit').elements]; controls.forEach(el=>el.disabled=true);
  try {
    const result=await request('/api/edit',{site,id},{revision,changes});
    if(site===state.site && seq===state.detailSeq) { renderDetail(result); message('Saved'); }
    if(site===state.site) await loadList();
  } catch(e) { if(site===state.site && seq===state.detailSeq) message(e.message); }
  finally { state.saving=false; controls.forEach(el=>el.disabled=false); }
};
$('reload').onclick=()=>{if(state.id) openRecord(state.id);};
$('q').oninput=loadList;
$('site').onchange=()=>{
  if(state.dirty && !confirm('Discard unsaved online edit?')) { $('site').value=state.site; return; }
  state.site=$('site').value; clearDetail(); $('records').replaceChildren(); message(''); loadList();
};
async function init(){
  const sites=await request('/api/sites');
  $('site').replaceChildren(...sites.map(site=>new Option(site.name,site.id)));
  state.site=$('site').value; await loadList();
}
init().catch(e=>message(e.message));
