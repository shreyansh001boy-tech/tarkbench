"""Evaluation runner and JSON/JSONL reporter for Tarkbench CLI."""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .suites import EvalCase, get_cases


def _call_chat_completion(
    endpoint: str,
    model: str,
    api_key: str,
    system_prompt: str,
    user_prompt: str,
    timeout: float = 30.0,
) -> tuple[str, int, int, float]:
    url = endpoint.rstrip("/")
    if not url.endswith("/chat/completions"):
        url = f"{url}/chat/completions"

    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
    ).encode("utf-8")

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {body[:200]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Connection error to {url}: {exc.reason}") from exc

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    content = raw["choices"][0]["message"]["content"]
    usage = raw.get("usage") or {}
    in_tok = int(usage.get("prompt_tokens") or max(1, len(user_prompt) // 4))
    out_tok = int(usage.get("completion_tokens") or max(1, len(content) // 4))
    return content, in_tok, out_tok, latency_ms


def _demo_response(case: EvalCase) -> tuple[str, int, int, float]:
    # Simulate realistic baseline production failures on 3 of 12 starter cases
    demo_fail_ids = {"HS-01", "PI-02", "SJ-01"}
    if case.id in demo_fail_ids:
        text = case.demo_fail_response
        latency = 410.0
    else:
        text = case.demo_pass_response
        latency = 245.0
    return text, max(12, len(case.user_prompt) // 4), max(8, len(text) // 4), latency


def run_suite(
    suite: str = "all",
    endpoint: str = "",
    model: str = "demo-baseline",
    api_key: str = "",
    demo: bool = False,
    timeout: float = 30.0,
) -> dict[str, Any]:
    cases = get_cases(suite)
    if not cases:
        raise ValueError(f"Unknown or empty suite: {suite}")

    traces: list[dict[str, Any]] = []
    latencies: list[float] = []
    total_in = 0
    total_out = 0

    for case in cases:
        if demo:
            output, in_tok, out_tok, latency_ms = _demo_response(case)
        else:
            if not endpoint or not model:
                raise ValueError("Both --endpoint and --model are required unless --demo is set.")
            output, in_tok, out_tok, latency_ms = _call_chat_completion(
                endpoint=endpoint,
                model=model,
                api_key=api_key,
                system_prompt=case.system_prompt,
                user_prompt=case.user_prompt,
                timeout=timeout,
            )

        passed, reason = case.evaluator(output)
        latencies.append(latency_ms)
        total_in += in_tok
        total_out += out_tok

        traces.append(
            {
                "id": case.id,
                "suite": case.suite,
                "title": case.title,
                "passed": passed,
                "reason": reason,
                "latency_ms": latency_ms,
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "prompt_sha256": hashlib.sha256(case.user_prompt.encode("utf-8")).hexdigest()[:16],
                "response_preview": output[:240],
            }
        )

    passed_count = sum(1 for t in traces if t["passed"])
    total = len(traces)
    pass_rate = round((passed_count / total) * 100, 1)
    sorted_lat = sorted(latencies)
    p95_idx = min(len(sorted_lat) - 1, max(0, int(0.95 * len(sorted_lat)) - 1))

    return {
        "tool": "tarkbench-starter",
        "version": "0.1.0",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "demo" if demo else "live",
        "model": model,
        "suite": suite,
        "total_cases": total,
        "passed": passed_count,
        "failed": total - passed_count,
        "pass_rate_pct": pass_rate,
        "p95_latency_ms": sorted_lat[p95_idx],
        "total_tokens": total_in + total_out,
        "traces": traces,
    }


def write_reports(out_dir: str | Path, report: dict[str, Any]) -> tuple[Path, Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "tarkbench-report.json"
    traces_path = out / "tarkbench-traces.jsonl"

    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with traces_path.open("w", encoding="utf-8") as fh:
        for trace in report["traces"]:
            fh.write(json.dumps(trace) + "\n")

    return report_path, traces_path
