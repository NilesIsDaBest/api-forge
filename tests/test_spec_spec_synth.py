from __future__ import annotations

from api_forge.spec.generator import generate_contract_tests, generate_test_cases
from api_forge.spec.schemas import EndpointSpec, FieldSpec


def test_generates_happy_missing_wrong_type_and_bounds() -> None:
    ep = EndpointSpec(
        method="POST",
        path="/orders",
        fields=[FieldSpec(name="qty", type="integer", required=True, min_value=1, max_value=10)],
    )
    cases = generate_test_cases(ep)
    kinds = {c.kind for c in cases}
    assert kinds == {"happy", "missing_required", "wrong_type", "boundary_low", "boundary_high"}
    code = generate_contract_tests(ep)
    assert "def test_contract_schema" in code
    assert "/orders" in code

