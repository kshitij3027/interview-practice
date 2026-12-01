import { makeServer } from './http.ts';
const port=Number(process.env.PORT||18763);
makeServer().listen(port,'127.0.0.1',()=>console.log(`LensCart on http://127.0.0.1:${port}`));
