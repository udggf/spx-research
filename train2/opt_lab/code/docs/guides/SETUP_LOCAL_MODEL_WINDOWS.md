# Running the AI on your own computer (free per call)

For the owner. Instead of paying an AI company per call, a Qwen model runs on the same Windows computer that records
the nights, through a free program called Ollama. Nothing leaves your computer, and there is no daily limit. The cost
is speed and quality: how fast it answers depends on your computer's graphics card, and the small models that fit on
an ordinary computer decide less well than the big paid ones. The check in step 6 measures both before you rely on it.

Items marked [check] are names and sizes that change: confirm them on the screen or on ollama.com.

**The quick way** (after installing Ollama, step 3, and the bot's Python, section 3 of
`SETUP_RECORDING_WINDOWS.md`): in PowerShell, in the bot's folder,

```powershell
powershell -ExecutionPolicy Bypass -File tools\setup_local_model.ps1
```

It downloads `qwen3.5:9b`, shows its speed and whether it runs on the graphics card, and runs the check of step 6
with `agent/profile.local.yaml`, a ready-made test profile for an 8 GB card (the release's own `agent/profile.yaml`
is left alone). If it says the model is not fully on the graphics card, run it again with `-Model qwen3.5:4b`. The
steps below are what it does, one by one.

## 1. What your computer has

Press Ctrl+Shift+Esc (Task Manager) → Performance:

- **GPU**: the name (NVIDIA GeForce RTX …, AMD Radeon …, or Intel … for a built-in one) and **Dedicated GPU memory**.
- **Memory**: the total RAM.

On a Mac: Apple menu → About This Mac shows the chip (M1, M2 …) and the memory.

## 2. Which model to start with

| Your computer | Start with [check the tags at ollama.com/library] | Download | What to expect |
|---|---|---|---|
| NVIDIA card with 8–16 GB of dedicated memory | `qwen3.5:9b` | about 6–7 GB | a few seconds an answer |
| NVIDIA card with 24 GB | `qwen3.6:27b` | about 17–19 GB | a few seconds, better decisions |
| Apple M-series with 16 GB or more | `qwen3.5:9b` | about 6–7 GB | a few seconds |
| No graphics card, or a built-in one | a smaller `qwen3.5` tag (they start below 1B) | 1–3 GB | tens of seconds or more an answer |

Guides put a modern processor alone at roughly 2–12 tokens a second and a mid-range NVIDIA card at 30–80, so the
same model can be ten times slower without a graphics card. A model larger than your graphics memory spills onto the
processor and slows down sharply.

**Your RTX 4060 (8 GB).** Start with `qwen3.5:9b`: about 6.6 GB, estimated around 40 tokens a second on the desktop
card, so an answer should take a few seconds. It is a tight fit: the laptop 4060 has a little less usable memory, so
if `ollama ps` (step 4) shows anything but `100% GPU`, use `qwen3.5:4b` instead (about 3.4 GB, estimated faster, a
little less capable). These are estimates from calculators, not measurements: step 6 measures yours.

## 3. Install Ollama

1. Download the Windows installer from https://ollama.com/download and run it.
2. It runs in the background and answers on `http://localhost:11434`. Check it in PowerShell:

   ```powershell
   ollama --version
   ```

## 4. Download the model and try it

```powershell
ollama pull qwen3.5:9b
ollama run qwen3.5:9b --verbose "Say hello in five words."
ollama ps
```

`--verbose` prints the speed (`eval rate`, tokens a second). `ollama ps` shows where the model runs: `100% GPU` is
what you want; `100% CPU` means the graphics card is not used (update its driver), and a split means the model and
its context are too big for the card.

## 5. Point the bot at it

For testing, `agent/profile.local.yaml` already holds these settings for an 8 GB card: pass `--profile
agent/profile.local.yaml` to `shadow.py`, `replay.py` and `tools/model_check.py`. To make the local model part of a
release, put the same in `agent/profile.yaml` (changing it is a new release):

```yaml
provider: ollama
model: qwen3.5:9b            # the tag you pulled
prompt_file: agent/prompts/v1.md
max_tokens: <yours>          # a ceiling on the answer; a decision is about 130 tokens
effort: none                 # none: answer without thinking first (much faster); on: think first
bar_seconds: <yours>
bars_lookback: <yours>
endpoint:
  base_url: http://localhost:11434
  answer_format: schema      # Ollama holds the answer to the decision format; json if the model struggles with it
  context_tokens: <yours>    # how much the model reads at once (see below)
price_per_mtok: {input: 0, output: 0, cache_read: 0, cache_write: 0}   # free
```

**The context matters.** Ollama silently drops the start of a prompt that is longer than the model's context, and
the start is the bot's instructions; its own default is reported as 4,096 tokens on cards under 24 GB. So the bot
sets the context on every call, and refuses to send a prompt that might not fit with its answer. The prompt is about
2,800 tokens (counted on the long side) with `answer_format: schema`, about 3,900 with `json`; the context must hold
that plus `max_tokens`. On an 8 GB card, 4,096 with a `max_tokens` of 600 fits the 9B model and leaves memory free; a
larger context takes more graphics memory. The check in step 6 prints the numbers.

### If you use LM Studio

LM Studio works too, through `agent/profile.lmstudio.yaml` (`provider: openai_compatible`, `answer_format:
schema`). Two things differ from Ollama:

1. **Switch the model's thinking off in LM Studio.** Qwen 3.5 thinks before it answers unless told not to; the bot
   cannot switch that off through LM Studio, and a 9B model that thinks takes about a minute a decision and uses up
   `max_tokens` before it answers (`model_check.py` then says "the model thought … and gave no answer"). Turn
   thinking off in the loaded model's settings in LM Studio: in the version on the owner's laptop (November 2026),
   tick "Reasoning Budget" and set it to 0. If your version has no such switch, use Ollama.
2. **`answer_format: schema` is required.** LM Studio refuses the plain JSON request ("'response_format.type' must
   be 'json_schema' or 'text'"); with `schema` it receives the decision format and holds every answer to it, so a
   field such as `underlying` cannot come back wrong. Do not edit `core/decision/agent.py` for this.

Set `base_url` to the address LM Studio's Developer tab shows (the file has port 1235; 1234 is LM Studio's usual one)
and `model` to the model's API identifier there.

## 6. Measure it before relying on it

```powershell
.venv\Scripts\python tools\model_check.py --calls 5 --deadline 120 --profile agent\profile.local.yaml
```

It asks the model five made-up decisions with the real instructions and prints, for each, how long the answer took
and whether it was a valid decision; the first includes loading the model into memory. Then:

- **Answers usable: 5 of 5** is the bar. If some are not usable with `answer_format: schema`, try `json`; if they
  are still not usable, try the next bigger model your computer can hold.
- **The slowest answer** sets your config: `agent.deadline_seconds` must be comfortably above it, and
  `agent.decision_interval_seconds` at least the deadline. An answer later than the deadline is never used.
- Add `--config config\preview.yaml` once your config is filled, to check against your own limits.

## 7. Keep it ready through the night

- Ollama unloads a model after a few minutes without a call [check: the default is 5 minutes], and loading it again
  costs time. If your decision interval is longer than that, set the environment variable `OLLAMA_KEEP_ALIVE` to a
  duration longer than your interval (Windows: Settings → System → About → Advanced system settings → Environment
  Variables), then quit and restart Ollama.
- Ollama starts with Windows [check in its settings]; `shadow.py` keeps the computer awake while it runs.
- The recorder, the bot and the model can share one computer; close other heavy programs at night.

## 8. What it does not suit

A cloud server with a graphics card costs far more each month than paying per call, so the free local model is for
your own computer. If the bot later moves to a cloud server, it would use a paid or free-tier service instead
(`docs/research/AI_MODELS_2026-10-29.md`).

Sources for the sizes and speeds: [Ollama models by VRAM (computingforgeeks)](https://computingforgeeks.com/ollama-models-cheat-sheet/),
[Ollama Qwen by memory (agenticwire)](https://www.agenticwire.news/article/ollama-qwen),
[Qwen 3.5 hardware guide (compute-market)](https://www.compute-market.com/blog/qwen-3-5-local-hardware-guide-2026),
[Ollama not using the GPU (runaihome)](https://runaihome.com/blog/ollama-not-using-gpu-fix-cpu-2026/),
[LLMs on Windows (llmhardware)](https://llmhardware.io/guides/how-to-run-llms-on-windows),
[Ollama issue 17969: thinking ignored on the OpenAI-style address](https://github.com/ollama/ollama/issues/17969),
[Ollama silent truncation (repofold)](https://repofold.dev/blog/ollama-silently-truncates-your-prompts),
[Ollama num_ctx defaults (particula)](https://particula.tech/blog/ollama-num-ctx-silent-prompt-truncation),
[Qwen 3.5 on an RTX 4060 (llmconfigurator)](https://llmconfigurator.com/en/can-i-run/qwen3-5-on-rtx-4060),
[Qwen 3.5 on an RTX 4060 laptop (llmconfigurator)](https://llmconfigurator.com/en/can-i-run/qwen3-5-on-rtx-4060-laptop-16gb),
[LLMs on an RTX 4060 (bestllmfor)](https://bestllmfor.com/guide/llm-rtx-4060/).

## 9. Using it on a night

```powershell
.venv\Scripts\python shadow.py --env preview --profile agent\profile.local.yaml            # live, nothing sent
.venv\Scripts\python replay.py --env preview --day 2026-11-16 --fresh-agent --profile agent\profile.local.yaml
```

Both need the paper account and your config; the replay needs a recorded night. The model's answers go through the
same checks and risk gate as any other.

