from __future__ import annotations

import argparse
import json
from pathlib import Path

from rich.console import Console
from rich.panel import Panel

from api_forge.schema.generator import emit_pydantic, emit_sql, emit_typescript, infer_model

_DEMO_JSON = {
    "id": 101,
    "username": "niles",
    "is_active": True,
    "balance": 42.5,
    "nickname": None,
    "profile": {
        "email": "niles@example.com",
        "tier": "pro",
    },
    "orders": [
        {"order_id": "ord_1", "amount": 19.99, "paid": True},
        {"order_id": "ord_2", "amount": 9.50, "paid": False},
    ],
}


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="schemabridge",
        description="Infer Pydantic v2, TypeScript, and SQL DDL from sample JSON.",
    )
    parser.add_argument("--input", type=Path, default=None, help="Path to sample JSON file.")
    parser.add_argument("--name", default="Root", help="Root model/table name.")
    parser.add_argument("--target", choices=["all", "pydantic", "typescript", "sql"], default="all")
    parser.add_argument("--demo", action="store_true", help="Run on a built-in demo payload.")
    parser.add_argument("--out-dir", type=Path, default=None, help="Write generated files to directory.")
    args = parser.parse_args()

    if args.demo or args.input is None:
        payload = _DEMO_JSON
        root_name = args.name if args.name != "Root" else "Account"
    else:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        root_name = args.name

    models = infer_model(payload, root_name=root_name)
    outputs = {
        "pydantic": ("models.py", emit_pydantic(models)),
        "typescript": ("models.ts", emit_typescript(models)),
        "sql": ("schema.sql", emit_sql(models, root_name=root_name)),
    }

    selected = list(outputs.keys()) if args.target == "all" else [args.target]
    console = Console()
    for key in selected:
        fname, content = outputs[key]
        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / fname).write_text(content, encoding="utf-8")
        console.print(Panel(content.rstrip(), title=f"{key.upper()} ({fname})"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

