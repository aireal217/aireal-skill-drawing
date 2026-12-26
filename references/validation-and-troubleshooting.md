# Validation and Troubleshooting Reference

Use this reference before trusting a CAD result or when a tool reports degraded, unsupported, or failed output.

## 1. Universal Validation Order

1. **Command result**: `ok`, exit code, `error_code`, `message`, `hint`.
2. **Artifact existence**: output path exists, size is non-zero, format is the requested format.
3. **Readback**: reopen the generated file and inspect; prefer `readback_verified: true`.
4. **Geometry facts**: units, scale, bounding box, entity/block/layer counts, lengths, areas, loops, volume, watertightness, clearance/interference.
5. **Integrity/diff**: audit findings, source-vs-output diff, no unintended changes to protected layers or source files.
6. **Visual confirmation**: render bounded crop/page image, inspect it, and compare with geometry facts.
7. **Delivery statement**: list assumptions, warnings, limitations, and unresolved items.

## 2. `maiyulao-cad` Field Checklist

### Inspect

- `active_layout` and `layouts`: confirm the requested sheet/model scope.
- `rich_other_layouts`, `paper_layouts_summary`: paper-space content may exist outside active layout.
- `xref_status`: unresolved attachments/overlays can remove content from view.
- `has_3d`, `needs_oda_fallback`, `oda_fallback_reason`: 3D solids or proprietary objects may not fully decode.
- `degraded`, `degraded_reasons`, `degraded_hints`, `warning_counts`, `warning_samples`.
- `missing_shx_fonts`, `undecodable_percent_codes`.
- `bbox`, `sheet_bbox`, `extents_bbox`, `bbox_outliers_excluded`.
- `title_block`, `frames`, `tables`, `design_notes`, `callout_clusters`.

### Measure

- `units`, `units_source`, `insunits_code`, `insunits_name`.
- `scale_source`, `scale_zones`, `unit_mismatch_warning`.
- `total_net_area_m2`, `header_insunits_area_m2`, `area_m2_unavailable_reason`.
- `area_certainty`, `net_area_error`, `loops_incomplete`, `degraded_reasons`.
- `total_visible_entities`, `total_inserts`, `by_block`, `by_layer`.
- `excluded_nonplot_layers`, `overlapping_block_duplicates_count`.

Do not convert CAD-unit area to square metres solely from a header or a guessed `1 unit = 1 mm`. Use calibrated dimensions or explicit user-provided scale. Report confidence.

### Render

- `out_path`, actual format, width/height, size.
- `visible_entities`, `drawn_primitives`, `text_drawn`, `text_greeked`.
- `unsupported_count`, `unsupported_kinds`, `recommend_fallback`, `fallback_reason`.
- `degraded`, `degraded_reasons`, `degraded_hints`, `font_source`.

### Audit

- `health.status`, `finding_count`, `critical_count`, `warning_count`, `info_count`.
- `dim_anomalies`, `dim_anchor_anomalies`, `dim_chain_anomalies`.
- `leader_bindings`, `closed_loops_count`, `loops_incomplete`.
- `db_integrity.is_clean`, `overlapping_block_duplicates`.
- `mcad.pmi` for GD&T, ISO 286 fits, threads, chamfers, roughness, balloons.

### Diff

- Summary added/removed/modified counts.
- Alignment method and tolerance when `--auto-align` is used.
- Redline output path exists and renders clearly.
- Confirm changes are semantically intended, not just any geometry difference.

## 3. Visual Review Protocol

1. Render a full overview at no more than 1200 px and about 100 KB.
2. Render one or more crops (`--norm` or `--bbox`) for geometry that is small, dense, or questionable.
3. Read the actual image. Confirm it is non-blank, in frame, oriented correctly, and not clipped.
4. Check text legibility, overlap, missing glyphs, dimension arrows, center marks, and title-block placement.
5. Use a grid or axis overlay when spatial coordinates matter.
6. State what the image confirms and what only numeric checks can confirm.

Important: `maiyulao-cad render` can report missing SHX font substitution even when the preview is still usable. If exact glyph shapes matter for manufacturing or drawing compliance, obtain licensed SHX fonts via `--shx-dir` or `MAIYULAO_SHX_DIR`, or use an explicit TTF `--font`.

## 4. Common Problems and Responses

| Symptom | Likely cause | Response |
| --- | --- | --- |
| `command not found` | Binary not installed or PATH changed | Check `/opt/homebrew/bin/maiyulao-cad`, install verified release, rerun `doctor --json` |
| `ok: false` with `error_code` | Parse, usage, missing file, invalid bbox, unsupported format, runtime | Read `message` and `hint`; fix arguments or report limitation; do not retry blindly |
| Wrong geometry from crop | Wrong `--norm`/`--bbox`, layout, or rotated UCS | Check `ucs_deg`, use `--no-rotate`, inspect `bbox`, recalculate |
| Missing sheet content | Active layout is Model or another sheet | Inspect `layouts`, use `--layout` or `--layout all` |
| Blank or partial drawing | Xrefs unresolved, hidden layers, 3D/proxy objects, unsupported entities | Check `xref_status`, `needs_oda_fallback`, `degraded_reasons`, `warning_counts`; state false-negative risk |
| Area in m2 is null | No calibrated scale; header units unverified | Check `area_m2_unavailable_reason`; calibrate using measured dimensions or user-provided scale |
| Area totals look wrong | Open loops, wrong layer, nested loops, nonplot layers, overlapping duplicates | Check `loops_incomplete`, `layer`, `gap-tol`, `closed_loop_count`, `excluded_nonplot_layers` |
| Text renders as boxes/substitutes | Missing SHX/CJK fonts | Supply licensed fonts with `--shx-dir` or `--font`; check doctor font search dirs |
| Render output extension differs | `--format` override | Read `out_path` from JSON |
| Edit rejected | Locked layer, ambiguous selector, shared block, invalid operation chain | Use narrower filters, inspect `impact`, dry run, protect critical layers, keep source intact |
| Non-watertight STL or failed solid check | Bad booleans/fillets, open shell, degenerate geometry | Fix model source first; do not deliver mesh as valid solid |
| Part does not fit printer | Build volume exceeded or orientation/brim margin ignored | Test bed fit with safety margin, split/rotate/reorient, report required change |
| Drawing annotation overlap | Views packed too close, dimension offsets too small, long title-block text | Increase view gap/scale, move offset, shorten/verify title text, rerun and inspect actual PDF |

## 5. Error and Exit Codes

`maiyulao-cad` exit codes:

- `0`: success.
- `1`: runtime, parse, or I/O error.
- `2`: CLI argument or usage error.

Common structured error codes include `FILE_NOT_FOUND`, `INVALID_BBOX`, `INVALID_ARGS`, `EMPTY_DRAWING`, `UNSUPPORTED_FORMAT`, `PARSE_ERROR`, `PREFLIGHT_ERROR`, `RUNTIME_ERROR`.

For command discovery, prefer:

```bash
maiyulao-cad schema <command> --json
maiyulao-cad <command> --help
maiyulao-cad eval --dts
```

over guessing flags or API names.
