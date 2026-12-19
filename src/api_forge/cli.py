from __future__ import annotations

import importlib
import sys

SUBCOMMANDS: dict[str, str] = {
    "schema": "api_forge.schema.cli",
    "spec": "api_forge.spec.cli",
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("api-forge — Unified schema & API contract suite: JSON schema emitters and contract test synthesis.")
        print("\nUsage:")
        for line in [
            f"  apiforge schema     -> from schema-bridge",
            f"  apiforge spec       -> from spec-synth",
        ]:
            print(line)
        print(f"\nRun `apiforge <subcommand> --help` for subcommand flags.")
        return 0

    sub = sys.argv[1]
    if sub not in SUBCOMMANDS:
        print(f"Unknown subcommand: {sub}. Available: {', '.join(SUBCOMMANDS)}")
        return 2

    mod = importlib.import_module(SUBCOMMANDS[sub])
    sys.argv = [f"apiforge {sub}", *sys.argv[2:]]
    result = mod.main()
    return int(result) if isinstance(result, int) else 0


if __name__ == "__main__":
    raise SystemExit(main())
