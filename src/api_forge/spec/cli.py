from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from api_forge.spec.generator import generate_contract_tests, generate_test_cases
from api_forge.spec.schemas import EndpointSpec, FieldSpec


def _demo_endpoint() -> EndpointSpec:
    return EndpointSpec(
        method="POST",
        path="/api/v1/expenses",
        fields=[
            FieldSpec(name="merchant", type="string", required=True, min_length=2),
            FieldSpec(name="amount", type="number", required=True, min_value=0.01, max_value=100000.0),
            FieldSpec(name="recurring", type="boolean", required=False),
        ],
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="specsynth",
        description="SpecSynth: API contract test & mock-payload generator.",
    )
    parser.add_argument("--demo", action="store_true", help="Synthesize contract tests for sample endpoint.")
    parser.add_argument("--out", default="generated_contract_tests.py", help="Output pytest file path.")
    args = parser.parse_args()

    endpoint = _demo_endpoint()
    cases = generate_test_cases(endpoint)
    Path(args.out).write_text(generate_contract_tests(endpoint), encoding="utf-8")

    console = Console()
    table = Table(title=f"SpecSynth Cases for {endpoint.method} {endpoint.path} ({len(cases)})")
    table.add_column("Case", style="cyan")
    table.add_column("Kind")
    table.add_column("Expected", justify="right")
    table.add_column("Payload")

    for c in cases:
        table.add_row(c.name, c.kind, str(c.expected_status), str(c.payload))
    console.print(table)
    console.print(f"[green]Generated pytest suite:[/green] {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

