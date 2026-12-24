export class Fault extends Error {constructor(status,message){super(message);this.status=status;}}
export function workspace(store,id){const w=store.get(id);if(!w)throw new Fault(404,'Unknown workspace');return w;}
export function account(w,id){const a=w.accounts.find(a=>a.id===id);if(!a)throw new Fault(404,'Unknown account');return a;}
export function search(w,q=''){const term=q.toLowerCase();return w.accounts.filter(a=>`${a.id} ${a.name}`.toLowerCase().includes(term));}
export function editNote(w,id,body){
  const a=account(w,id);
  if(!body||typeof body.note!=='string'||body.note.length>500||!Number.isInteger(body.revision)||body.revision<1)throw new Fault(400,'Invalid note or revision');
  if(a.revision!==body.revision)throw new Fault(409,'Account changed');
  if(a.note!==body.note){a.note=body.note;a.revision++;}return a;
}
