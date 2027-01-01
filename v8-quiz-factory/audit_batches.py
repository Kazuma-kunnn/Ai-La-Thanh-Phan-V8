import json, subprocess, sys, os
from pathlib import Path

root = Path(__file__).resolve().parent
env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
res = {}
for n in range(1, 41):
    p = root / "batches" / f"batch_{n:02d}.json"
    plan = json.loads((root / "plans" / f"plan_{n:02d}.json").read_text(encoding="utf-8"))
    want = [s["id"] for s in plan["slots"]]
    if not p.exists():
        res[n] = "MISSING"
        continue
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        res[n] = f"BAD_JSON {e}"
        continue
    if [x.get("id") for x in data] != want:
        res[n] = "ID_MISMATCH"
        continue
    r = subprocess.run([sys.executable, str(root / "validate_v8_quiz.py"), str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    res[n] = "PASS" if (r.returncode == 0 and "BATCH STATUS: 100% PASS" in r.stdout) else "FAIL"
print(json.dumps(res, ensure_ascii=False))
print("PASS:", sorted(k for k, v in res.items() if v == "PASS"))
print("NOT PASS:", {k: v for k, v in res.items() if v != "PASS"})
