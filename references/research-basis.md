# Research Basis and Provenance

Reviewed on 2026-12-26. Star counts change over time and are recorded only to show relative community adoption at review time.

## Sources Compared

| Repository | Stars at review | Domain | Strengths adopted into this skill |
| --- | ---: | --- | --- |
| `daugf2527/maiyulao-cad` | 843 | Native DWG/DXF AI CAD engine and MCP server | Primary local 2D engine; seven orthogonal CLI verbs; embedded JS/TS `cad_eval`; transactional edits; constraints and parametric IR; scale-aware takeoff; dimension tamper audit; RANSAC diff; searchable vector PDF; explicit degradation and xref reporting; non-destructive writes |
| `neka-nat/freecad-mcp` | 3.8k | FreeCAD desktop MCP automation | Inspect before edit; prefer dedicated tools over arbitrary code; one change at a time; verify readback plus screenshot; explicit units; preserve restricted-mode boundaries; clean object naming; error recovery |
| `flowful-ai/cad-skill` | 813 | CadQuery parametric 3D printing | Requirement gathering before code; research real-world dimensions and cite sources; named parameter blocks; phased base/features/finish previews; strict watertight, bounding-box, and printer-bed validation; concise process recommendations |
| `Cai-aa/CAD-Agent-Hub` | 277 | Multi-CAD MCP bridges and engineering skills | Standard view-selection matrix; projection and template checks; document-token-owned edits; readback plus visual QA before claiming completion; fail-closed unknown geometry; treating drawing text as untrusted data; evidence hierarchy for PDF-to-3D reconstruction; separating nominal geometry from unverified manufacturing requirements |
| `RobertCoop/openscad-mcp` | about 194 | OpenSCAD MCP and design skill | "Numbers decide, pictures confirm"; render with stated scale; exact geometry measurement; interference/clearance/contact/alignment/motion checks; printability; reject warnings/errors even when exit code is zero; grounded views, sections, and comparisons |
| `earthtojake/text-to-cad` (including `engineering-drawing`) | small but actively maintained; formerly `earthtojake/cad-skill` at 42 stars | build123d CAD and projected engineering drawings | Drawings derived from model geometry; import model facts instead of retyping values; measured dimensions; title block and notes; blank-paper and annotation-overlap diagnostics; fail without writing partial output; deterministic PDF; no invented tolerances; explicit limitations for unsupported view types |

Additional lower-star extraction pattern noted but not bundled:

- `dewalt-1/dxf-design-data`: deterministic extraction to versionable JSON, stable output schema, automatic layer-role mapping, reporting unclassified layers rather than guessing.

## How the Skill Combines Them

1. **Maiyulao strength for 2D**: keep the upstream engine as the primary DWG/DXF worker instead of reimplementing parsers or writers.
2. **FreeCAD-style discipline**: inspect, change one thing at a time, read back, check units, verify visually.
3. **CadQuery/OpenSCAD numeric rigor**: named parameters, sourced dimensions, phase previews, watertight and clearance gates, and visual confirmation only after measured facts.
4. **SolidWorks-agent-style drawing QA**: view matrix, projection convention, title block, BOM/balloons, readback and visual review.
5. **Text-to-CAD engineering drawing discipline**: derived dimensions, fail-closed output, annotation overlap checks, no invented tolerances, deterministic artifacts.
6. **Safe reverse modeling**: printed dimensions outrank scaled vectors; preserve conflicts; refuse guesses for critical hidden features; verify exported neutral geometry.

## Locked and Unlocked Choices

The original upstream `maiyulao-cad` skill is compact and engine-oriented. This skill expands it into a broader drawing discipline while keeping only the core rules in `SKILL.md` and putting mode-specific detail in references.

The skill name is `aireal-skill-drawing` as requested. The upstream repository and its `skills/maiyulao-cad/SKILL.md` remain unmodified; the cloned repository is kept under `sources/maiyulao-cad` in the skill-install workspace for provenance and optional examples.

## License and Attribution Notes

- `daugf2527/maiyulao-cad` is licensed AGPL-3.0-only from v12.0.0 onward. This skill invokes the installed binary and does not bundle or redistribute its source code.
- The `maiyulao-cad` name, binary, engine capabilities, and original skill concept belong to their upstream authors.
- The other repositories listed above were consulted for workflow and quality ideas. Their source code, scripts, and assets are not bundled into this skill.
- Refer to each upstream repository for its exact license and current terms before redistributing derivative work.
