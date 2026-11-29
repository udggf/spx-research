"""Generate SPY_Anatomy_A100_Search_v1.ipynb from a100_core.py (cells split on '# %%' markers).
python build_a100_nb.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "a100_core.py"), encoding="utf-8").read()
parts = src.split("\n# %% ")
head, cells = parts[0], parts[1:]
md = """# SPY trade anatomy - A100 search v1 (pre-registered 22 Nov 2026)

Rules: `PREREG_2026-11-22_a100-search-v1.md`. The notebook decides; nothing is chosen by hand.

1. **Runtime > Run all.** Cell 1 asks for **`a100_main.zip`** (2016-2023).
   - Stage 1 (cells 3-6): searches 13,860 entry / stop / exit / filter settings for each of the 72 setups on 2016-19, confirms the
     choice on 2020-23 (Holm across setups), random-entry benchmark and Monte Carlo, then saves the finalists and the book.
   - Stage 2 (cell 7): strict ML filter. LightGBM sees 197 inputs (incl. 23 confluence counts of 72 indicator votes and 30 AFML microstructure / memory / entropy inputs, addendum 1) read at the signal minute on 5m, 15m, 1h, 4h and daily (plus the
     forming 1h / 4h / daily bar and the session), is fitted on 2016-19 only (walk-forward by year) and judged once on 2020-23
     against the rules-only book.
   - Cell 8 leaves the lockbox closed; cell 9 downloads `a100_results.zip`.
2. **Lockbox, once:** set `OPEN_LOCKBOX = True` in cell 8 and run it. It asks for **`a100_lockbox.zip`** (2024-01-02 .. 2025-10-31)
   only if there are finalists or stage 2 passed. Then run cell 9 again. Re-running cell 8 shows the saved result.

No GPU is used (numba on the CPU cores): choose a CPU runtime. It takes about 5-15 minutes with 8+ cores.
Real money stays the owner's switch whatever the result."""


def lines(s):
    s = s.rstrip("\n").split("\n")
    return [x + "\n" for x in s[:-1]] + [s[-1]]


nb = {"cells": [{"cell_type": "markdown", "metadata": {}, "source": lines(md)}], "metadata": {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
    "colab": {"provenance": []}}, "nbformat": 4, "nbformat_minor": 0}
for i, c in enumerate(cells):
    title, body = c.split("\n", 1)
    code = ("# " + title + "\n" + body) if i else ("# " + title + "\n" + head.split("\n", 2)[-1] + "\n" + body)
    nb["cells"].append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": lines(code)})
out = os.path.join(HERE, "SPY_Anatomy_A100_Search_v1.ipynb")
json.dump(nb, open(out, "w", encoding="utf-8"), indent=1)
compile("\n".join("".join(c["source"]) for c in nb["cells"][1:]), "nb", "exec")
print("wrote", out, len(nb["cells"]), "cells")
