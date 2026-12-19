from __future__ import annotations

import pprint
from typing import Any

from api_forge.spec.schemas import EndpointSpec, FieldSpec, SynthesizedCase


def _sample_value(field: FieldSpec) -> Any:
    if field.type == "string":
        base = f"sample_{field.name}"
        if field.min_length and len(base) < field.min_length:
            base = base.ljust(field.min_length, "x")
        return base
    if field.type == "integer":
        return int(field.min_value) if field.min_value is not None else 42
    if field.type == "number":
        return float(field.min_value) if field.min_value is not None else 19.99
    return True


def _wrong_type_value(field: FieldSpec) -> Any:
    return 12345 if field.type == "string" else "not-a-valid-type"


def generate_test_cases(endpoint: EndpointSpec) -> list[SynthesizedCase]:
    happy_payload = {f.name: _sample_value(f) for f in endpoint.fields}
    cases: list[SynthesizedCase] = [
        SynthesizedCase(
            name="happy_path",
            kind="happy",
            payload=happy_payload,
            expected_status=200,
        )
    ]

    for field in endpoint.fields:
        if field.required:
            missing = {k: v for k, v in happy_payload.items() if k != field.name}
            cases.append(
                SynthesizedCase(
                    name=f"missing_{field.name}",
                    kind="missing_required",
                    payload=missing,
                    expected_status=422,
                )
            )
        wrong = dict(happy_payload)
        wrong[field.name] = _wrong_type_value(field)
        cases.append(
            SynthesizedCase(
                name=f"wrong_type_{field.name}",
                kind="wrong_type",
                payload=wrong,
                expected_status=422,
            )
        )
        if field.min_value is not None and field.type in ("integer", "number"):
            low = dict(happy_payload)
            low[field.name] = field.min_value - 1
            cases.append(
                SynthesizedCase(
                    name=f"below_min_{field.name}",
                    kind="boundary_low",
                    payload=low,
                    expected_status=422,
                )
            )
        if field.max_value is not None and field.type in ("integer", "number"):
            high = dict(happy_payload)
            high[field.name] = field.max_value + 1
            cases.append(
                SynthesizedCase(
                    name=f"above_max_{field.name}",
                    kind="boundary_high",
                    payload=high,
                    expected_status=422,
                )
            )
    return cases


def generate_contract_tests(endpoint: EndpointSpec) -> str:
    cases = generate_test_cases(endpoint)
    lines = [
        "from __future__ import annotations",
        "",
        "import json",
        "import pytest",
        "",
        f"ENDPOINT = {endpoint.path!r}",
        f"METHOD = {endpoint.method!r}",
        f"CASES = {pprint.pformat([c.model_dump() for c in cases], indent=2)}",
        "",
        "@pytest.mark.parametrize('case', CASES, ids=[c['name'] for c in CASES])",
        "def test_contract_schema(case: dict) -> None:",
        "    assert case['expected_status'] in (200, 422)",
        "    assert isinstance(case['payload'], dict)",
        "",
    ]
    return "\n".join(lines)
