import {request,scoped} from './api.mjs';
const $=id=>document.getElementById(id);
const state={depot:'',q:'',generation:0,view:null};
function el(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function message(text){$('status').textContent=text;}
async function refresh(){
  const generation=++state.generation, depot=state.depot, q=state.q;
  if(!depot)return;
  message('Loading…');
  try{
    const view=await request(scoped('/api/workspace',depot,{q}));
    if(generation!==state.generation)return;
    state.view=view;render();message('Ready');
  }catch(e){if(generation===state.generation)message(e.message);}
}
async function mutate(path,body,depot){
  try{await request(scoped(path,depot),{method:'PATCH',body});if(state.depot===depot)await refresh();}
  catch(e){if(state.depot===depot){await refresh();if(state.depot===depot)message(e.message+' — refreshed; retry your edit.');}}
}
function render(){
  const {stops,zones,depot}=state.view;
  $('stops').replaceChildren();$('zones').replaceChildren();
  for(const s of stops){
    const row=el('article'), note=el('input'), save=el('button','Save note');
    note.value=s.note;note.maxLength=500;note.setAttribute('aria-label',`Note ${s.id}`);
    save.onclick=()=>mutate(`/api/stops/${encodeURIComponent(s.id)}`,{revision:s.revision,note:note.value},depot.id);
    row.append(el('span',`${s.id} · ${s.name}`),el('span',`(${s.x??'?'}, ${s.y??'?'}) · ${s.team??'Unassigned'} · ${s.source}`),note,save);$('stops').append(row);
  }
  if(!stops.length)$('stops').append(el('p','No matching stops'));
  for(const z of zones){
    const row=el('article'),button=el('button',z.active?'Disable':'Enable');
    button.onclick=()=>mutate(`/api/zones/${encodeURIComponent(z.id)}`,{policyRevision:depot.policyRevision,active:!z.active},depot.id);
    row.append(el('span',`${z.id} · ${z.team} · priority ${z.priority}`),el('span',`Bounds ${z.bounds.join(', ')} · ${z.cutouts.length} cutouts`),button);$('zones').append(row);
  }
}
$('depot').onchange=()=>{state.depot=$('depot').value;state.view=null;$('stops').replaceChildren();$('zones').replaceChildren();refresh();};
$('search').oninput=()=>{state.q=$('search').value;refresh();};
$('refresh').onclick=refresh;
try{for(const d of await request('/api/depots')){const option=el('option',d.name);option.value=d.id;$('depot').append(option);}state.depot=$('depot').value;await refresh();}catch(e){message(e.message);}
