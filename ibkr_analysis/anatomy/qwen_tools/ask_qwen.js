// Ask Qwen (Alibaba Cloud Model Studio, owner's account) from the laptop. The key is read from the DASHSCOPE_API_KEY environment variable; never printed or saved.
// Usage: node ask_qwen.js NAME PROMPT_FILE [model]   -> writes qwen_out/NAME.md and appends tokens (no content) to qwen_out/ledger.csv
// Streams the answer (a long non-streamed answer hits node's 5-minute header timeout).
const fs = require('fs'), path = require('path');
const [,, name, pf, model = 'qwen4-max'] = process.argv; const k = process.env.DASHSCOPE_API_KEY;
if (!k || !name || !pf) { console.log('usage: node ask_qwen.js NAME PROMPT_FILE [model]  (needs DASHSCOPE_API_KEY)'); process.exit(1); }
const out = path.join(__dirname, '..', 'qwen_out'); fs.mkdirSync(out, { recursive: true }); const prompt = fs.readFileSync(pf, 'utf8'); const t0 = Date.now();
(async () => {
  const r = await fetch('https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions', { method: 'POST', headers: { Authorization: 'Bearer ' + k, 'Content-Type': 'application/json' },
    body: JSON.stringify({ model, messages: [{ role: 'user', content: prompt }], max_tokens: Number(process.env.QWEN_MAX || (/^kimi/.test(model) ? 96000 : 32000)), ...(/^qwen/.test(model) ? { enable_thinking: true, thinking_budget: Number(process.env.QWEN_THINK || 12000) } : {}), stream: true, stream_options: { include_usage: true } }) });   // cap thinking so the answer fits (a full 32k of thinking left no answer)
  if (!r.ok) { console.log('HTTP', r.status, (await r.text()).slice(0, 300)); process.exit(1); }
  let txt = '', rsn = '', buf = '', u = {}, fin = '', mdl = model; const dec = new TextDecoder();
  for await (const chunk of r.body) {
    buf += dec.decode(chunk, { stream: true }); let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1); if (!line.startsWith('data:')) continue; const d = line.slice(5).trim(); if (d === '[DONE]') continue;
      let j; try { j = JSON.parse(d); } catch (e) { continue; } if (j.model) mdl = j.model; if (j.usage) u = j.usage;
      const c = j.choices && j.choices[0]; if (c) { if (c.delta && c.delta.content) txt += c.delta.content; if (c.delta && c.delta.reasoning_content) rsn += c.delta.reasoning_content; if (c.finish_reason) fin = c.finish_reason; }
    }
  }
  fs.writeFileSync(path.join(out, name + '.md'), txt); if (!txt && rsn) fs.writeFileSync(path.join(out, name + '.reasoning.md'), rsn);   // no answer: keep the thinking for diagnosis const lf = path.join(out, 'ledger.csv'); if (!fs.existsSync(lf)) fs.writeFileSync(lf, 'utc,name,model,input,output,seconds\n');
  fs.appendFileSync(lf, [new Date().toISOString(), name, mdl, u.prompt_tokens, u.completion_tokens, Math.round((Date.now() - t0) / 1000)].join(',') + '\n');
  console.log('QWEN_END', mdl, fin, 'tokens in', u.prompt_tokens, 'out', u.completion_tokens, '|', txt.length, 'characters ->', path.join('qwen_out', name + '.md'));
})().catch(e => { console.log('error', e.message, e.cause && e.cause.code); process.exit(1); });
