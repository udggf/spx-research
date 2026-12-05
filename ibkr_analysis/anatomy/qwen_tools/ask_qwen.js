// Ask Qwen (Alibaba Cloud Model Studio, owner's account) from the laptop. The key is read from the DASHSCOPE_API_KEY environment variable; never printed or saved.
// Usage: node ask_qwen.js NAME PROMPT_FILE [model]   -> writes qwen_out/NAME.md and appends tokens (no content) to qwen_out/ledger.csv
const fs = require('fs'), path = require('path');
const [,, name, pf, model = 'qwen4-max'] = process.argv; const k = process.env.DASHSCOPE_API_KEY;
if (!k || !name || !pf) { console.log('usage: node ask_qwen.js NAME PROMPT_FILE [model]  (needs DASHSCOPE_API_KEY)'); process.exit(1); }
const out = path.join(__dirname, '..', 'qwen_out'); fs.mkdirSync(out, { recursive: true }); const prompt = fs.readFileSync(pf, 'utf8'); const t0 = Date.now();
fetch('https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions', { method: 'POST', headers: { Authorization: 'Bearer ' + k, 'Content-Type': 'application/json' },
  body: JSON.stringify({ model, messages: [{ role: 'user', content: prompt }], max_tokens: 32000 }), signal: AbortSignal.timeout(1800000) })
  .then(async r => { const t = await r.text(); if (!r.ok) { console.log('HTTP', r.status, t.slice(0, 300)); process.exit(1); }
    const j = JSON.parse(t); const txt = j.choices[0].message.content || ''; fs.writeFileSync(path.join(out, name + '.md'), txt); const u = j.usage || {};
    const lf = path.join(out, 'ledger.csv'); if (!fs.existsSync(lf)) fs.writeFileSync(lf, 'utc,name,model,input,output,seconds\n');
    fs.appendFileSync(lf, [new Date().toISOString(), name, j.model, u.prompt_tokens, u.completion_tokens, Math.round((Date.now() - t0) / 1000)].join(',') + '\n');
    console.log('QWEN_END', j.model, j.choices[0].finish_reason, 'tokens in', u.prompt_tokens, 'out', u.completion_tokens, '|', txt.length, 'characters ->', path.join('qwen_out', name + '.md')); })
  .catch(e => { console.log('error', e.message); process.exit(1); });
