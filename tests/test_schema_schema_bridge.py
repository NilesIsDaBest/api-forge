from __future__ import annotations

import importlib.util
from pathlib import Path

from api_forge.schema.generator import emit_pydantic, emit_sql, emit_typescript, infer_model


def test_generates_pydantic_ts_and_sql_with_nested_models(tmp_path: Path) -> None:
    sample = {
        "id": 7,
        "name": "Ada",
        "score": 98.5,
        "active": True,
        "note": None,
        "meta": {"role": "admin"},
        "items": [{"sku": "A1", "qty": 2}],
    }
    models = infer_model(sample, root_name="User")

    py_code = emit_pydantic(models)
    assert "class User(BaseModel):" in py_code
    assert "class Meta(BaseModel):" in py_code
    assert "class Item(BaseModel):" in py_code
    assert "note: Any | None = None" in py_code

    # Verify generated Pydantic module imports cleanly and validates the sample
    mod_path = tmp_path / "generated_models.py"
    mod_path.write_text(py_code, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("generated_models", mod_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    instance = mod.User.model_validate(sample)
    assert instance.id == 7
    assert instance.meta.role == "admin"
    assert instance.items[0].sku == "A1"

    ts_code = emit_typescript(models)
    assert "export interface User" in ts_code
    assert "note?: unknown | null;" in ts_code
    assert "items: Item[];" in ts_code

    sql_code = emit_sql(models, root_name="User")
    assert "CREATE TABLE user (" in sql_code
    assert "id INTEGER PRIMARY KEY NOT NULL" in sql_code
