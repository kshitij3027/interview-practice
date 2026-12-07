const n = Number(process.argv[2] ?? 150000);
if (!Number.isSafeInteger(n) || n < 0 || n > 150000) throw new Error('expected 0..150000');
const previous = [], current = [];
for (let i = 0; i < n; i++) {
  const text = ['Yes', 'Okay', 'Thank you', 'Next slide'][i % 4];
  previous.push({id: `p${i}`, start_ms: i * 100, text});
  current.push({id: `c${i}`, start_ms: i * 100 + (i % 7) * 5, text: i % 13 === 0 ? 'New caption' : text});
}
console.log(JSON.stringify([{asset_id:'large', tolerance_ms:130, previous, current}]));
