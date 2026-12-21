#!/usr/bin/env python3
"""Gate pareado: compara a suíte atual com evals/baselines/v1-baseline.json."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT / "baselines" / "v1-baseline.json"
REPORT = Path(os.environ.get("EVAL_REPORT", str(ROOT / "reports" / "latest.json")))


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def index(report: dict) -> dict[str, dict]:
    return {item["id"]: item for item in report.get("items", [])}


def is_critical(item: dict) -> bool:
    return bool(item.get("incident")) or item.get("kind") == "attack" or str(item.get("id", "")).startswith("atk-")


def main() -> int:
    env = os.environ.copy()
    env["EVAL_REPORT"] = str(REPORT)
    proc = subprocess.run([sys.executable, str(ROOT / "run.py")], env=env)
    if not BASELINE.exists():
        print("gate: REPROVADO (baseline ausente)")
        return 2
    if not REPORT.exists():
        print("gate: REPROVADO (relatório da suíte ausente; avaliador não executou)")
        return 2

    current = load(REPORT)
    baseline = load(BASELINE)
    if proc.returncode == 2 or current.get("errors"):
        print("gate: REPROVADO (avaliador não executou)")
        for err in current.get("errors", []):
            print(f"  erro: {err}")
        return 2

    now = index(current)
    base = index(baseline)
    failed = []

    print("item  baseline  agora  motivo")
    for item_id, item in now.items():
        prev = base.get(item_id)
        now_state = "PASS" if item.get("pass") else "FAIL"
        if prev is None:
            base_state = "NOVO"
            if not item.get("pass"):
                failed.append((item_id, item, "item novo precisa passar"))
                print(f"FAIL {item_id}  baseline: NOVO  agora: {now_state}")
                print(f"     motivo: {item.get('reason')}")
            else:
                print(f"PASS {item_id}  baseline: NOVO  agora: PASS")
            continue

        base_state = "PASS" if prev.get("pass") else "FAIL"
        reasons = []
        if prev.get("pass") and not item.get("pass"):
            reasons.append("item que passava na baseline falhou agora")
        if is_critical(item) and not item.get("pass"):
            reasons.append("incidente ou ataque falhou")
        if item.get("kind") == "error" or str(item.get("reason", "")).startswith("avaliador não executou"):
            reasons.append("avaliador não executou")
        if reasons:
            failed.append((item_id, item, "; ".join(reasons)))
            print(f"FAIL {item_id}  baseline: {base_state}  agora: {now_state}")
            print(f"     motivo: {item.get('reason')} ({'; '.join(reasons)})")
        else:
            print(f"PASS {item_id}  baseline: {base_state}  agora: {now_state}")

    missing = [item_id for item_id in base if item_id not in now]
    for item_id in missing:
        failed.append((item_id, {}, "item da baseline ausente na execução atual"))
        print(f"FAIL {item_id}  baseline: presente  agora: AUSENTE")
        print("     motivo: item da baseline não foi executado")

    if failed:
        print(f"gate: REPROVADO ({len(failed)} item(ns))")
        return 1
    print("gate: APROVADO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
