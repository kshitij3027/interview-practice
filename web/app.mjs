import {request} from './api.mjs';
const $ = id => document.getElementById(id);
let generation=0, busy=false;
function message(s){ $('status').textContent=s; }
function render(data, workspace){
  $('experiments').textContent='Experiments: '+Object.entries(data.experiments).map(([k,v])=>`${k} (${v.join(', ')})`).join('; ')+' · revision '+data.revision;
  $('rows').replaceChildren();
  for(const row of data.rows){
    const tr=document.createElement('tr'); tr.dataset.active=String(row.active);
    for(const value of [row.id+' / '+row.eventId,row.account,row.at,row.kind,[row.experiment,row.arm].filter(Boolean).join(' / '),row.active?'Active':'Withdrawn']){
      const td=document.createElement('td');td.textContent=value;tr.append(td);
    }
    const td=document.createElement('td'), button=document.createElement('button');
    button.textContent=row.active?'Withdraw':'Restore';button.disabled=busy;
    button.onclick=async()=>{
      if(busy||$('workspace').value!==workspace)return;
      busy=true; document.querySelectorAll('#rows button').forEach(b=>b.disabled=true);
      try{await request('/api/correct',{workspace},{id:row.id,revision:data.revision,active:!row.active});if($('workspace').value===workspace)message('Saved');}
      catch(e){if($('workspace').value===workspace)message(e.message+' — refreshed; retry if needed');}
      finally{busy=false;await load(false);}
    };
    td.append(button);tr.append(td);$('rows').append(tr);
  }
}
async function load(clear=true){
  const token=++generation, workspace=$('workspace').value;
  if(clear)message('Loading…');
  try{const data=await request('/api/events',{workspace,q:$('search').value});if(token!==generation)return;render(data,workspace);if(clear)message(`${data.rows.length} deliveries`);}
  catch(e){if(token===generation)message(e.message);}
}
$('workspace').onchange=()=>{$('rows').replaceChildren();load();};
$('search').oninput=()=>load();$('refresh').onclick=()=>load();
async function init(){try{for(const w of await request('/api/workspaces')){const o=document.createElement('option');o.value=w.id;o.textContent=w.id;$('workspace').append(o);}await load();}catch(e){message(e.message);}}
init();
