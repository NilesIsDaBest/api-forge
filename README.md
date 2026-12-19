# api-forge

Unified schema & API contract suite: JSON schema emitters and contract test synthesis.

## Included Tools
| Command | Module | Merged From |
| --- | --- | --- |
| `apiforge schema` | `api_forge.schema` | `schema-bridge` |
| `apiforge spec` | `api_forge.spec` | `spec-synth` |

## Quick Start
```bash
pip install -e .
apiforge --help
apiforge schema --demo
pytest -v
```
