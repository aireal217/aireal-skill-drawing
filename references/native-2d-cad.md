# Native 2D CAD Reference

This reference covers `maiyulao-cad` v12.5.0 for DWG, DXF, DWS, DWT, and DST sheet sets. It is the default route for native 2D CAD tasks because it runs locally without AutoCAD, ODA, Python, or a GUI.

## 1. Environment

```bash
maiyulao-cad doctor --json
maiyulao-cad --version
```

Healthy checks show:

- `ok: true`
- `runtime: "pure-rust-standalone"`
- `python_required: false`
- `oda_required: false`
- `mcp.structured: true`

If the binary is missing, prefer the official installer or release asset with SHA-256 verification. On this Mac it is installed at `/opt/homebrew/bin/maiyulao-cad`.

For MCP:

```json
{
  "mcpServers": {
    "maiyulao-cad": {
      "command": "maiyulao-cad",
      "args": ["mcp"]
    }
  }
}
```

Codex registration on this machine:

```bash
codex mcp add maiyulao-cad -- /opt/homebrew/bin/maiyulao-cad mcp
```

The default MCP profile is `compiler`, exposing one tool: `cad_eval`. Call `{"code":"return cad.dts();"}` to discover the embedded JS/TS API. Legacy profiles (`core`, `aec`, `mcad`, `full`, `extended`) are opt-in.

## 2. Reading Rules

1. Run `inspect` before `render`. Use structured fields to understand the file.
2. Never dump the entire drawing into context. Use summary mode, `query`, `--fields`, `--budget-tokens`, spatial filters, and bounded previews.
3. Check these fields before conclusions:
   - `active_layout`, `layouts`, `rich_other_layouts`, `paper_layouts_summary`
   - `xref_status`, `has_3d`, `needs_oda_fallback`, `oda_fallback_reason`
   - `degraded`, `degraded_reasons`, `degraded_hints`, `warning_counts`
   - `missing_shx_fonts`, `undecodable_percent_codes`
   - `title_block`, `design_notes`, `tables`, `frames`, `dims`, `texts`
4. For folders, `inspect <dir> -o <catalog_dir> --json` builds a searchable catalog.
5. Every CLI command should use `--json`. Errors are structured: `{ "ok": false, "error_code": "...", "message": "...", "hint": "..." }`.

## 3. Seven Core CLI Verbs

### `inspect`

```bash
maiyulao-cad inspect drawing.dwg --json
maiyulao-cad inspect drawing.dwg --layout "A1" --json
maiyulao-cad inspect drawing.dwg --layout all --json
maiyulao-cad inspect drawing.dwg --preview overview.jpg --grid --max-px 1200 --max-kb 100 --json
maiyulao-cad inspect ./drawings -o ./catalog --json
```

Use `--context` / `--save-context` to persist project domain and unit hints such as `{"domain":"mcad","base_unit":"mm"}`.

### `query`

```bash
maiyulao-cad query drawing.dwg --text "M10|DN100|DOOR" --regex --json
maiyulao-cad query drawing.dwg --instances --layer A-DOOR --json
maiyulao-cad query drawing.dwg --layer A-WALL --type LINE,ARC --bbox -100,-100,500,500 --json
maiyulao-cad query drawing.dwg --dependencies 1A2B --json
```

`--bbox` takes native model-space coordinates and supports negative values. `--norm` takes fractions in `[0,1]`, not 0-1000.

### `measure`

```bash
maiyulao-cad measure drawing.dwg --json
maiyulao-cad measure drawing.dwg --csv-dir ./takeoff --json
maiyulao-cad measure drawing.dwg --loops --layer A-AREA --min-area 10 --gap-tol 1.0 --json
maiyulao-cad measure drawing.dwg --instances --json
```

Quantity rules:

- Check `units`, `units_source`, `scale_source`, `scale_zones`, `unit_mismatch_warning`.
- `total_net_area_m2` is populated only when physical scale/units are verified. If uncalibrated it remains `null`; `header_insunits_area_m2` is only an unverified header fallback.
- Check `area_m2_unavailable_reason`, `area_certainty`, `loops_incomplete`, and `degraded_reasons`.
- Check `excluded_nonplot_layers`, `total_inserts`, `by_block`, and `by_layer` before quoting totals.
- Always inspect evidence fields such as layer, handle, bounding box, scale source, and confidence when present.

### `render`

```bash
maiyulao-cad render drawing.dwg -o preview.png --grid --max-px 1200 --max-kb 100 --json
maiyulao-cad render drawing.dwg -o drawing.pdf --layout all --json
maiyulao-cad render drawing.dwg -o drawing.svg --theme dark --json
maiyulao-cad render sheets.dwg -o ./out_pdfs --split-frames --format pdf --json
maiyulao-cad render drawing.dwg -o detail.png --norm 0.35,0.35,0.65,0.65 --labels-json labels.json --json
```

Rules:

- Always read the reported `out_path`; format override can change the extension.
- Split-frame PDF mode reports `items[].pdf_path` and `combined_pdf_path`.
- Keep vision previews small and cropped; render actual images and inspect them.
- Check `degraded`, `degraded_reasons`, `unsupported_count`, `recommend_fallback`, and `text_greeked`.

### `audit`

```bash
maiyulao-cad audit drawing.dwg --json
maiyulao-cad audit drawing.dwg --domain mcad --json
maiyulao-cad audit drawing.dwg --domain aec --with-axes --json
maiyulao-cad audit drawing.dwg --standards office.dws --json
```

Audit checks include dimension tamper/override anomalies, anchor snapping, chain closure, leader binding, closed-loop area checks, database integrity, duplicate overlaps, AEC/MCAD semantic packs, and standards compliance.

### `diff`

```bash
maiyulao-cad diff old.dwg new.dwg --json
maiyulao-cad diff old.dwg new.dwg --auto-align -o redline.pdf --json
maiyulao-cad diff old.dwg new.dwg --with-axes -o redline.jpg --json
```

`--auto-align` uses RANSAC plus Umeyama alignment for shifted or rotated revisions.

### `annotate`

```bash
maiyulao-cad annotate drawing.dwg -o reviewed.dxf --note "100,200,Check clearance" --include-audit --json
maiyulao-cad annotate --create plan.json -o plan.dwg --json
```

## 4. Embedded JS/TS API (`cad_eval` / `eval`)

Run scripts with:

```bash
maiyulao-cad eval --file script.js --json
maiyulao-cad eval --code 'return cad.dts();' --json
```

### Inspect and query in one session

```js
const doc = cad.open("plan.dwg", { layout: "Model" });
const summary = doc.summary();
const hiddenTexts = doc.texts({ include_hidden: true }).filter((t) => t.layer_hidden);
const fakeDims = doc.dimensions().filter(
  (d) => d.is_overridden && Math.abs(d.mismatch_delta) > 1
);
const duplicates = doc.duplicateSegments();
return {
  summary,
  hiddenCount: hiddenTexts.length,
  fakeDims,
  duplicateCount: duplicates.length,
};
```

Available document helpers include `summary()`, `entities()`, `texts()`, `dimensions()`, `inserts()`, `loops()`, and `duplicateSegments()`.

### Create a drawing

```js
const d = new cad.Drawing({ units: "mm", dimension_height: 8 });
d.layer("OUTLINE", { color: 7 }).layer("DIM", { color: 32 });
d.rect(0, 0, 120, 80, { layer: "OUTLINE" });
d.circle(25, 40, 6, { layer: "OUTLINE" });
d.circle(95, 40, 6, { layer: "OUTLINE" });
d.linearDim([0, 0], [120, 0], { layer: "DIM", axis: "x", offset: -14 });
const saved = d.save("plate.dwg");
return saved;
```

Use `.raw({...})` for writer entities not wrapped as `Drawing` methods. Writer limits:

- `spline`: degree plus control points only; no knots, weights, or fit points.
- `ellipse`: full ellipses only; no start/end arc parameters.
- `hatch`: polygonal polyline loops only; `SOLID` and `ANSI31` patterns only.
- `cad.create(fullSpec, out)` accepts the complete Rust writer schema, including linetypes, dimension/text styles, layouts, blocks, and operations.

### Transactional edit

```js
const doc = cad.open("apartment.dwg", { layout: "Model", auto_rotate: false });
const doors = doc
  .inserts({ block: "Door900" })
  .filter((door) => door.x === 3900 && door.y === 180);
const result = doc
  .beginEdit()
  .move(doors, 300, 0)
  .protect({ layers: ["WALL"] })
  .commit("apartment-moved.dwg");
const diff = cad.diff("apartment.dwg", "apartment-moved.dwg");
return { result, diff };
```

Use `dryRun` first for complex edits. Read `impact`, `receipt`, and `diff`; declare `expected_changes` when you need a closed-world guarantee. Do not edit locked or shared graphics without checking the supported operation list.

### Constraint sketch and parametric IR

```js
const s = cad.sketch()
  .point("a", 0, 0, { fixed: true })
  .point("b", 120, 0)
  .line("ab", "a", "b")
  .horizontal("ab")
  .distance("a", "b", 100);
const solved = s.solve();
const d = new cad.Drawing({ units: "mm" });
s.emitTo(d, { layer: "OUTLINE" });
return { solvedOk: solved.ok, saved: d.save("sketch.dxf") };
```

For parametric dependency graphs use `cad.ir({ units: "mm" })`, named parameters, primitives, patterns, assertions, `evaluate()`, `patchParams()`, and `compileTo()`. See the upstream `examples/flange-sketch-ir.js` and `examples/apartment.js`.

### Other high-value API families exposed by `cad.dts()`

- Dimensions and annotation: `linearDim`, `alignedDim`, `radialDim`, `diameterDim`, `angularDim`, `leader`, `multileader`, `table`, `attdef`, `text`, `mtext`.
- Geometry operations: `fillet`, `chamfer`, `offset`, `trim`, `extend`, `breakAt`, `mirror`, `array`, `join`, `polarArray`, `axisGrid`, and native polygon Boolean/offset helpers `cad.booleanPolygons` and `cad.offsetPolygon`.
- Layout helpers: `layout`, `autoLayoutLabels`, `cad.layoutLabels` for non-overlapping label placement around geometry or obstacles.
- Parametric lift: `doc.decompileIR()` lifts drawing entities into a ConstructionIR graph for controlled parameter patches.
- Vector PDF import:

  ```js
  return cad.importPdf("drawing.pdf", "from-pdf.dxf", {
    page: 1,
    scale: "auto",
    mode: "recover",
    curveMode: "native",
    images: "skip",
  });
  ```

  This materializes a page into `*Model_Space` of an AC1027 DXF/DWG. It fails closed on raster-only or high-coverage hybrid scans unless `allowPartialHybrid: true`. In verification, a native PDF round trip preserved vector entities but changed model-space coordinates and reported `scale_source: "uncalibrated"`; do not assume 1:1 coordinate identity. Always verify geometry, units, scale, and clipping after import instead of assuming the PDF page is complete.

## 5. MCP Profiles

- Default: `maiyulao-cad mcp` exposes `cad_eval`.
- Legacy JSON profiles: `maiyulao-cad mcp --profile core` exposes `cad_inspect`, `cad_query`, `cad_measure`, `cad_render`, `cad_audit`, `cad_diff`, and `cad_annotate`.
- Extended profiles: `aec`, `mcad`, `full`, `extended`.
- External xref sandbox defaults to the drawing directory tree. Use `--allow-external-xrefs` only when required and authorized.

## 6. Useful Examples in the Upstream Repo

The cloned upstream repository is at `sources/maiyulao-cad` in the skill-install workspace:

- `examples/apartment.js`: room drawing with blocks, layers, labels, dimensions, area check.
- `examples/flange-sketch-ir.js`: parametric flange, polar pattern, IR parameter patch, assertion rollback.
- `examples/drawing.md`: comprehensive writer, edit, layout, plotting, and operation contract.
- `examples/*.json`: declarative creation/edit fixtures.

Do not assume upstream examples exist on another machine; treat them as optional local references. Treat runnable examples as syntax demonstrations, not proof of design intent. During installation verification, `examples/flange-sketch-ir.js` compiled successfully but its `irSaved` bbox reached `xmax: 169` even though the outer circle radius was `100`, because the IR polar pattern placement did not match the seed's existing offset. Always inspect the resulting bbox and geometry, and prefer the simpler `Drawing.polarArray(...)` when its behavior matches the design.
