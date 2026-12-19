from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


def to_pascal(name: str) -> str:
    parts = [p for p in re.split(r"[^a-zA-Z0-9]+", name) if p]
    return "".join(p[:1].upper() + p[1:] for p in parts) or "Model"


def to_snake(name: str) -> str:
    s1 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s2 = re.sub(r"[^a-zA-Z0-9]+", "_", s1).strip("_").lower()
    return s2 or "field"


@dataclass
class FieldSpec:
    name: str
    kind: str  # str, int, float, bool, any, object, list
    nullable: bool = False
    ref_model: str | None = None
    item_kind: str | None = None
    item_ref: str | None = None


@dataclass
class ModelSpec:
    name: str
    fields: list[FieldSpec] = field(default_factory=list)


def _infer_value(value: Any, field_name: str, models: dict[str, ModelSpec]) -> FieldSpec:
    if value is None:
        return FieldSpec(name=field_name, kind="any", nullable=True)
    if isinstance(value, bool):
        return FieldSpec(name=field_name, kind="bool")
    if isinstance(value, int):
        return FieldSpec(name=field_name, kind="int")
    if isinstance(value, float):
        return FieldSpec(name=field_name, kind="float")
    if isinstance(value, str):
        return FieldSpec(name=field_name, kind="str")
    if isinstance(value, dict):
        model_name = to_pascal(field_name)
        infer_model(value, model_name, models)
        return FieldSpec(name=field_name, kind="object", ref_model=model_name)
    if isinstance(value, list):
        if not value:
            return FieldSpec(name=field_name, kind="list", item_kind="any")
        sample = value[0]
        singular = field_name[:-1] if field_name.endswith("s") and len(field_name) > 1 else f"{field_name}_item"
        if isinstance(sample, dict):
            item_model = to_pascal(singular)
            merged: dict[str, Any] = {}
            for row in value:
                if isinstance(row, dict):
                    for k, v in row.items():
                        if k not in merged or merged[k] is None:
                            merged[k] = v
            infer_model(merged, item_model, models)
            return FieldSpec(name=field_name, kind="list", item_kind="object", item_ref=item_model)
        sub = _infer_value(sample, singular, models)
        return FieldSpec(name=field_name, kind="list", item_kind=sub.kind, item_ref=sub.ref_model)
    return FieldSpec(name=field_name, kind="any", nullable=True)


def infer_model(data: dict[str, Any], root_name: str = "Root", models: dict[str, ModelSpec] | None = None) -> dict[str, ModelSpec]:
    if models is None:
        models = {}
    fields: list[FieldSpec] = []
    for k, v in data.items():
        fields.append(_infer_value(v, k, models))
    models[root_name] = ModelSpec(name=root_name, fields=fields)
    return models


def _py_type(f: FieldSpec) -> str:
    if f.kind == "object" and f.ref_model:
        base = f.ref_model
    elif f.kind == "list":
        if f.item_kind == "object" and f.item_ref:
            base = f"list[{f.item_ref}]"
        else:
            inner = "Any" if f.item_kind in (None, "any") else f.item_kind
            base = f"list[{inner}]"
    elif f.kind == "any":
        base = "Any"
    else:
        base = f.kind
    return f"{base} | None" if f.nullable else base


def emit_pydantic(models: dict[str, ModelSpec]) -> str:
    lines = [
        "from typing import Any",
        "from pydantic import BaseModel",
        "",
    ]
    for model in models.values():
        lines.append(f"class {model.name}(BaseModel):")
        if not model.fields:
            lines.append("    pass")
        else:
            for f in model.fields:
                py_name = to_snake(f.name)
                default = " = None" if f.nullable else ""
                lines.append(f"    {py_name}: {_py_type(f)}{default}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _ts_type(f: FieldSpec) -> str:
    mapping = {"str": "string", "int": "number", "float": "number", "bool": "boolean", "any": "unknown"}
    if f.kind == "object" and f.ref_model:
        base = f.ref_model
    elif f.kind == "list":
        inner = f.item_ref if (f.item_kind == "object" and f.item_ref) else mapping.get(f.item_kind or "any", "unknown")
        base = f"{inner}[]"
    else:
        base = mapping.get(f.kind, "unknown")
    return f"{base} | null" if f.nullable else base


def emit_typescript(models: dict[str, ModelSpec]) -> str:
    lines: list[str] = []
    for model in models.values():
        lines.append(f"export interface {model.name} {{")
        for f in model.fields:
            opt = "?" if f.nullable else ""
            lines.append(f"  {f.name}{opt}: {_ts_type(f)};")
        lines.append("}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def emit_sql(models: dict[str, ModelSpec], root_name: str = "Root") -> str:
    sql_map = {"str": "TEXT", "int": "INTEGER", "float": "REAL", "bool": "BOOLEAN", "any": "JSONB", "object": "JSONB", "list": "JSONB"}
    lines: list[str] = []
    for model in models.values():
        table = to_snake(model.name)
        lines.append(f"CREATE TABLE {table} (")
        col_lines: list[str] = []
        for f in model.fields:
            col = to_snake(f.name)
            col_type = sql_map.get(f.kind, "TEXT")
            null_clause = "" if f.nullable else " NOT NULL"
            pk = " PRIMARY KEY" if col == "id" else ""
            col_lines.append(f"  {col} {col_type}{pk}{null_clause}")
        lines.append(",\n".join(col_lines))
        lines.append(");")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
