import {campaigns,campaign,saveDraft} from './api.mjs';
const $=id=>document.getElementById(id);
let current=null, generation=0;
const status=text=>{$('status').textContent=text};
function show(data){current=data;$('live').textContent=JSON.stringify(data.live,null,2);$('draft').value=JSON.stringify(data.draft,null,2);status('Draft revision '+data.revision);$('save').disabled=false;}
async function load(){const token=++generation;current=null;$('save').disabled=true;$('live').textContent='';$('draft').value='';status('Loading…');try{const data=await campaign($('campaign').value);if(token===generation)show(data)}catch(e){if(token===generation)status(e.message)}}
$('campaign').onchange=load;$('reload').onclick=load;
$('save').onclick=async()=>{if(!current)return;let draft;try{draft=JSON.parse($('draft').value)}catch{status('Invalid JSON');return}const token=++generation,base=current;$('save').disabled=true;$('draft').disabled=true;try{const data=await saveDraft(base.id,base.revision,draft);if(token===generation)show(data)}catch(e){if(token===generation)status(e.message+'; reload to see current revision')}finally{if(token===generation)$('save').disabled=false;$('draft').disabled=false}};
try{for(const id of await campaigns())$('campaign').add(new Option(id,id));await load()}catch(e){status(e.message)}
