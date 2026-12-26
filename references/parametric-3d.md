# Parametric 3D CAD Reference

Use this reference when the deliverable is a solid model, assembly, printable part, or 3D-derived drawing.

## 1. Tool Selection

Prefer tools in this order when available:

1. **`cad` CLI / text-to-cad build123d**: strong 3D solid modeling, inspection, STEP export, DXF/flat patterns, engineering drawings, viewer snapshots.
2. **CadQuery**: mature Python parametric modeling with OpenCASCADE, good for mechanical parts and STL export.
3. **OpenSCAD**: readable CSG scripting, good for simple printable parts; require logs to be clean and meshes manifold.
4. **FreeCAD (MCP or CLI)**: full desktop parametric CAD; best when the user already uses FreeCAD or needs native document objects/FEM.
5. **Native commercial CAD bridges**: SolidWorks, CATIA, Siemens NX, Fusion, AutoCAD only when that application and its MCP bridge are installed and licensed.

Do not hand-roll volumetric booleans from primitives when a proven CAD kernel is available. Use the kernel for solids, fillets, chamfers, shells, joints, export, and measurement.

## 2. Requirements First

Ask conversationally, focusing only on what changes the design:

- What is the object, and what does it hold, protect, mount, or connect to?
- What are the must-fit dimensions and mating interfaces?
- How is it mounted or attached (screws, snap-fit, adhesive, magnets, clamp, bearing, shaft)?
- What material and manufacturing process are intended (FDM, CNC, sheet metal, molding)?
- What are the functional constraints (load, ventilation, cable routing, water resistance, motion, service access)?
- What process limits apply (build volume, nozzle/layer height, minimum wall, tool access, bend radius)?
- Only if relevant: aesthetic preferences, color, surface finish, branding.

Useful defaults when unspecified:

- Units: millimetres.
- Origin: centre of the main part or a meaningful mating datum; symmetric parts centered on XY.
- Base: rests on XY plane (Z=0) unless another orientation is requested.
- Output: closed positive-volume solids.
- Small plastic enclosure wall: 2.0-3.0 mm.
- Cosmetic fillet: 1.0-3.0 mm only where geometry is safe.
- M3/M4/M5 normal clearance holes: 3.4/4.5/5.5 mm unless a standard or fit requires otherwise.
- FDM baseline: 0.4 mm nozzle, PLA, 0.2 mm layer, 2 walls, 15% infill, orientation with a stable flat face on the bed.

Ask a focused clarification only when missing information makes the model impossible, fit-critical, safety-critical, or compliance-bound. Otherwise proceed with explicit assumptions.

## 3. Research Real-World Dimensions

When the part interfaces with an existing product or standard component:

- Search official drawings, datasheets, standards, or reputable teardown sources.
- Cross-reference at least two sources when fit is precision-critical.
- Put sourced dimensions in the parameter block with a short source comment.
- Do not guess connector size, hole patterns, PCB footprints, bearing dimensions, or screw clearances when a source is available.

When measuring an object from a photo:

- Ask for a photo with a tape measure or ruler in the same plane for each critical axis.
- Read where the object ends, verify the tape hook reference, and use model markings/labels to find the real specification.
- Keep user-measured critical values as named parameters so they are easy to correct before manufacturing.
- Note that a photo answers visible geometry, not hidden depth.

## 4. Script Structure

Use a clear parameter block and one function/module per part:

- Named dimensions and tolerances at the top.
- Units stated in comments.
- Origin, base plane, and each part's local/global placement explicit.
- Comments only where they explain non-obvious design intent or sourced dimensions.
- Deterministic export tessellation settings so repeated builds are comparable.
- Keep the model source beside its exported artifacts, using the same basename where practical.

Example structure:

```python
# PARAMETERS (mm)
width = 60.0
depth = 40.0
height = 25.0
wall = 2.0
bolt_clearance = 0.3

def make_part():
    # Build base, functional features, then finishing.
    ...

result = make_part()
```

## 5. Phased Build and Review

For anything beyond a trivial one-feature part:

1. **Phase 1: base shape.** Overall dimensions, shell, base, major interfaces. Export/render, self-check proportions and dimensions, then show the user.
2. **Phase 2: functional features.** Holes, cutouts, bosses, ribs, slots, ventilation, snap-fits, mounting features. Export/render, verify positions and booleans, then show the user.
3. **Phase 3: finishing and delivery.** Fillets, chamfers, edge cleanup, full manufacturing review, final export and recommendations.

For very simple parts, combine phases and state what was combined. For a real manufacturing deliverable, do not skip dimensional and geometry verification.

## 6. Numeric Verification Gate

One rule dominates: **numbers decide, pictures confirm**. A rendered image is a low-bandwidth summary and can look plausible while hiding a missing wall, tiny gap, or non-manifold seam.

Run tool-supported checks:

- Valid, closed/watertight solid; positive volume; no unintended shells.
- Measured bounding box matches intended X/Y/Z within stated tolerance.
- Hole diameters, positions, depths, wall thickness, and minimum feature sizes match requirements.
- Assembly interference/clearance/contact checks across the relevant range.
- Moving assemblies checked in closed, intermediate, and open poses; separate overlapping parts.
- FDM bed fit tested when the part is large; allow internal safety margin.
- OpenSCAD builds reject any `ERROR`, `WARNING`, assertion failure, unknown module, missing include, or empty top-level object even if exit code is zero.
- Exported STL/3MF/DXF/STEP/PDF files exist, are non-empty, and reopen or reimport successfully.

After numeric checks, render multiple grounded views or sections:

- Use stated scale and axes/grid when possible.
- Inspect for wrong orientation, feature on wrong face, inverted geometry, missing center marks, and visible interference.
- Use zoomed crops for tiny features instead of relying on one overview image.

## 7. Manufacturing and Delivery Notes

Deliver the source script, native/neutral geometry, preview, and validation summary together.

For 3D printing, give a short recommendation rather than dumping every slicer option:

- Baseline: PLA, 0.2 mm layer, 2 walls, 15% gyroid infill, no supports, stable face on bed.
- Increase walls/infill or choose PETG for load-bearing brackets, hooks, hinges, or hot/outdoor use.
- Add brim or mouse ears for tall narrow parts or large flat plates.
- Use TPU for gaskets/grips only when the process supports it.
- Call out unavoidable supports or overhang risk.
- Do not claim FDM parts are food-safe or skin-safe without appropriate material and post-processing guidance.

For machined or sheet-metal parts, state the process assumptions and any features that require tool access, minimum radius, bend relief, or tolerance verification.
