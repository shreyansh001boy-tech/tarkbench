"""Command-line interface for Tarkbench starter evaluation."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .runner import run_suite, write_reports
from .suites import list_suites


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tarkbench",
        description="Tarkbench starter CLI — 12-case safety, Hinglish, and JSON reliability check by Experimentlab.",
    )
    parser.add_argument("--version", action="version", version=f"tarkbench {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Run the starter evaluation suite against an endpoint or --demo.")
    check.add_argument("--endpoint", default=os.environ.get("TARKBENCH_ENDPOINT", ""), help="OpenAI-compatible base URL (e.g. https://api.openai.com/v1)")
    check.add_argument("--model", default=os.environ.get("TARKBENCH_MODEL", "demo-baseline"), help="Model ID to test")
    check.add_argument("--api-key", default=os.environ.get("TARKBENCH_API_KEY") or os.environ.get("OPENAI_API_KEY", ""), help="Bearer API key (or set TARKBENCH_API_KEY / OPENAI_API_KEY)")
    check.add_argument("--suite", default="all", choices=["all", "hinglish_safety", "prompt_injection", "structured_json"], help="Starter suite to run")
    check.add_argument("--demo", action="store_true", help="Run offline simulation mode without an API key")
    check.add_argument("--out", default="./tarkbench-out", help="Output directory for JSON and JSONL reports")
    check.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout per request in seconds")

    sub.add_parser("list-suites", help="List available starter evaluation suites.")
    return parser


def _print_scorecard(report: dict) -> None:
    print(f"\nTarkbench Starter v{report['version']}  |  mode={report['mode']}  |  model={report['model']}")
    print("-" * 78)
    for t in report["traces"]:
        badge = "PASS" if t["passed"] else "FAIL"
        print(f"[{badge}] {t['id']:<6} {t['suite']:<18} {t['title']} ({t['latency_ms']}ms)")
        if not t["passed"]:
            print(f"       -> {t['reason']}")
    print("-" * 78)
    print(
        f"Score: {report['passed']}/{report['total_cases']} passed "
        f"({report['pass_rate_pct']}%)  |  p95: {report['p95_latency_ms']}ms  |  tokens: {report['total_tokens']}"
    )
    if report["failed"] > 0:
        print("\nNext step: Need a 300-case domain audit (BFSI, Hinglish voice, EU AI Act) or private fine-tuning?")
        print("  India: https://experimentlab.in  |  EU: https://eu.experimentlab.dev")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "list-suites":
        for name, count in list_suites().items():
            print(f"{name:<20} {count} cases")
        return 0

    if args.command == "check":
        try:
            report = run_suite(
                suite=args.suite,
                endpoint=args.endpoint,
                model=args.model,
                api_key=args.api_key,
                demo=args.demo,
                timeout=args.timeout,
            )
        except Exception as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        report_path, traces_path = write_reports(args.out, report)
        _print_scorecard(report)
        print(f"\nSaved: {report_path} & {traces_path}")
        return 0 if report["failed"] == 0 else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
