import {request} from './api.mjs';
const $=id=>document.getElementById(id);let rows=[],selected=null,epoch=0;
function status(s){$('status').textContent=s;}
function render(){
  $('accounts').replaceChildren(...rows.map(a=>{const li=document.createElement('li'),b=document.createElement('button');b.textContent=`${a.name} (${a.id}) — ${a.region}`;b.onclick=()=>{selected=a.id;detail();};li.append(b);return li;}));detail();
}
function detail(){const a=rows.find(a=>a.id===selected);$('detail').hidden=!a;if(!a)return;$('name').textContent=a.name;$('note').value=a.note;$('raw').textContent=JSON.stringify(a.overrides,null,2);}
async function load(){const n=++epoch,w=$('workspace').value;status('Loading…');try{const [a,c]=await Promise.all([request('/api/accounts',{workspace:w,q:$('search').value}),request('/api/config',{workspace:w})]);if(n!==epoch)return;rows=a;$('config').textContent=JSON.stringify(c,null,2);render();status('');}catch(e){if(n===epoch)status(e.message);}}
$('workspace').onchange=()=>{selected=null;rows=[];render();$('config').textContent='';load();};$('search').oninput=load;$('refresh').onclick=load;
$('save').onclick=async()=>{const a=rows.find(a=>a.id===selected);if(!a)return;const w=$('workspace').value,n=epoch;try{await request('/api/note',{workspace:w,id:a.id},{note:$('note').value,revision:a.revision});if(n===epoch&&selected===a.id)await load();}catch(e){if(n===epoch&&selected===a.id)status(e.message);}};
try{const ws=await request('/api/workspaces');for(const w of ws){const o=document.createElement('option');o.value=w.id;o.textContent=w.name;$('workspace').append(o);}await load();}catch(e){status(e.message);}
