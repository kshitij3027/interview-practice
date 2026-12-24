import {createServer} from 'node:http';
import {createStore} from './store.mjs';
import {handler} from './http.mjs';
export function makeServer(){return createServer(handler(createStore()));}
if(process.argv[1]&&new URL('file://'+process.argv[1]).href===import.meta.url){makeServer().listen(Number(process.env.PORT||8080),'127.0.0.1',()=>console.log('Switchboard ready'));}
