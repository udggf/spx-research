"""Generate SPY_Method_Bot_MB1_A100.ipynb from mb1_core.py (cells split on '# %% ' markers).  py -3.14 build_mb1_nb.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "mb1_core.py"), encoding="utf-8").read()
parts = src.split("\n# %% "); head, cells = parts[0], parts[1:]
md = """# SPY method bot MB1 - A100 search (29 Nov 2026)

Rules: `PREREG_2026-11-29_method-bot-mb1_v1.md`. Your written process as rules; the A100 searches 629,856 rule sets for money. Market candles
only: none of your trades or answers are in this notebook.

1. **Runtime > Change runtime type > A100 GPU**, then **Runtime > Run all**.
2. Cell 1 asks for **`cr1_spy_bars.npz`** (12 MB, in `D:\0dte\colab_kit\chart_reader_cr1\`).
3. Cells 2-4 build the chart state (about 5-10 min). Cell 5 scores every rule set (a few minutes on the A100).
4. Cell 6 picks on 2017-21, confirms on 2022-24; cell 7 opens 2025-26 once, only if a rule passed.
5. Cell 8 downloads **`mb1_results.zip`**: put it in `D:\0dte\colab_kit\method_bot_mb1\` and tell Claude (real option prices are
   checked on the laptop)."""


def lines(s):
    s = s.rstrip("\n").split("\n"); return [x + "\n" for x in s[:-1]] + [s[-1]]


nb = {"cells": [{"cell_type": "markdown", "metadata": {}, "source": lines(md)}], "metadata": {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
    "accelerator": "GPU", "colab": {"provenance": [], "gpuType": "A100"}}, "nbformat": 4, "nbformat_minor": 0}
for i, c in enumerate(cells):
    title, body = c.split("\n", 1)
    code = ("# " + title + "\n" + body) if i else ("# " + title + "\n" + head.split('"""', 2)[-1].lstrip("\n") + body)
    nb["cells"].append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": lines(code)})
out = os.path.join(HERE, "SPY_Method_Bot_MB1_A100.ipynb"); json.dump(nb, open(out, "w", encoding="utf-8"), indent=1)
print("wrote", out, len(nb["cells"]), "cells")
