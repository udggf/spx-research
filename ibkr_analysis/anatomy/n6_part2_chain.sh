#!/bin/sh
# Plan N6 part 2, real run: only after the scrambled-outcome run has ended cleanly. Null shuffles first; the gate script itself refuses to run unless they passed.
cd $HOME/mm/ag_work; PY=$HOME/mm/venv/bin/python
until grep -q "SMOKE_A_END" n6_smoke_out/gate_gate_A.log 2>/dev/null; do sleep 30; done
echo "PART2_START $(date -u +%FT%TZ) script $(sha256sum n6_gate_train2_v1.py | cut -c1-16)" > n6_out/part2_chain.log
if grep -q "GATE:" n6_smoke_out/gate_gate_A.log && grep -q "STAGE 0" n6_smoke_out/gate_null_A.log && ! grep -qE "Traceback|STOP:" n6_smoke_out/gate_null_A.log n6_smoke_out/gate_gate_A.log; then
  echo "scrambled run clean" >> n6_out/part2_chain.log
  nice -n 5 $PY n6_gate_train2_v1.py null > n6_out/null.log 2>&1 && nice -n 5 $PY n6_gate_train2_v1.py gate > n6_out/gate.log 2>&1
else
  echo "scrambled run NOT clean: nothing real was run" >> n6_out/part2_chain.log
fi
echo "PART2_CHAIN_END $(date -u +%FT%TZ)" >> n6_out/part2_chain.log
