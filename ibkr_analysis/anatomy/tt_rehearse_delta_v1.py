#!/usr/bin/env python3
"""Amendment 3 rehearsal check: prints ONLY the planted-minus-real changes of the primary and first-touch means (not the real values)."""
import json
P, R = json.load(open("tt_out/tt_plant.json")), json.load(open("tt_out/tt_result.json"))
dp = P["primary_A30"]["mean_bp"] - R["primary_A30"]["mean_bp"]; dc = P["control_first_touch_A30"]["mean_bp"] - R["control_first_touch_A30"]["mean_bp"]
print(f"primary change {dp:+.2f} bp (need >= 3.5) | first-touch change {dc:+.2f} bp | gap {dp - dc:+.2f} (need >= 2) | rehearsal {'PASS' if dp >= 3.5 and dp - dc >= 2 else 'FAIL'}")
