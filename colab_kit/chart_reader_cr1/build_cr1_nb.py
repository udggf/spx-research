"""Generate SPY_Chart_Reader_CR1_A100.ipynb from cr1_core.py (cells split on '# %% ' markers).  py -3.14 build_cr1_nb.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "cr1_core.py"), encoding="utf-8").read()
parts = src.split("\n# %% "); head, cells = parts[0], parts[1:]
md = """# SPY chart reader CR1 - A100 pre-training (29 Nov 2026)

Rules: `PREREG_2026-11-29_chart-reader-cr1_v1.md`. Market candles only: no trades or answers of yours are in this notebook.

1. **Runtime > Change runtime type > A100 GPU**, then **Runtime > Run all**.
2. Cell 1 asks for **`cr1_spy_bars.npz`** (12 MB, in `D:\\0dte\\colab_kit\\chart_reader_cr1\\`).
3. Cell 5 trains for about 30-40 minutes and prints a line every 1,000 steps. The "hidden-block" number should fall below its zero-guess, and
   "quintile" below 1.609. If not, it learned nothing: stop and tell Claude.
4. Cell 7 downloads **`cr1_results.zip`** (about 270 MB). Put it in `D:\\0dte\\colab_kit\\chart_reader_cr1\\` and tell Claude.
   The scoring against your trades is done on the laptop."""


def lines(s):
    s = s.rstrip("\n").split("\n"); return [x + "\n" for x in s[:-1]] + [s[-1]]


nb = {"cells": [{"cell_type": "markdown", "metadata": {}, "source": lines(md)}], "metadata": {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
    "accelerator": "GPU", "colab": {"provenance": [], "gpuType": "A100"}}, "nbformat": 4, "nbformat_minor": 0}
for i, c in enumerate(cells):
    title, body = c.split("\n", 1)
    code = ("# " + title + "\n" + body) if i else ("# " + title + "\n" + head.split('"""', 2)[-1].lstrip("\n") + body)
    nb["cells"].append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": lines(code)})
out = os.path.join(HERE, "SPY_Chart_Reader_CR1_A100.ipynb"); json.dump(nb, open(out, "w", encoding="utf-8"), indent=1)
print("wrote", out, len(nb["cells"]), "cells")
