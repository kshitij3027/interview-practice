import assert from 'node:assert/strict';
const base='http://127.0.0.1:18763';
const data=await (await fetch(base+'/api/products')).json();assert.ok(data.products.length>0);assert.ok(data.revision>=1);
for(const path of ['/','/app.js','/api.js','/basket.js','/style.css'])assert.equal((await fetch(base+path)).status,200);
console.log('Catalog and browser assets served successfully');
