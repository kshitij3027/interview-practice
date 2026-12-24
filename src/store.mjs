import {readFileSync} from 'node:fs';
export function createStore(){
  const data=JSON.parse(readFileSync(new URL('../fixtures/workspaces.json',import.meta.url),'utf8'));
  const spaces=new Map(data.map(w=>[w.id,w]));
  return {list:()=>[...spaces.values()].map(({id,name})=>({id,name})),get:id=>spaces.get(id)};
}
