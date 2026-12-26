#!/usr/bin/env python3
"""Verify the installed maiyulao-cad binary with a real create/measure/render loop."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


JS_CREATE = r"""
const d = new cad.Drawing({ units: "mm" });
d.layer("OUTLINE", { color: 7 }).layer("HOLES", { color: 3 });
d.rect(0, 0, 120, 80, { layer: "OUTLINE" });
d.circle(25, 40, 6, { layer: "HOLES" });
d.circle(95, 40, 6, { layer: "HOLES" });
return d.save("smoke-plate.dxf");
"""


def find_binary() -> str:
    candidate = shutil.which("maiyulao-cad")
    if candidate:
        return candidate
    fallback = Path("/opt/homebrew/bin/maiyulao-cad")
    if fallback.exists():
        return str(fallback)
    raise FileNotFoundError(
        "maiyulao-cad not found on PATH or at /opt/homebrew/bin/maiyulao-cad"
    )


def run_json(binary: str, *args: str, cwd: Path | None = None) -> dict:
    proc = subprocess.run(
        [binary, *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(args)}\n"
            f"stdout: {proc.stdout[:2000]}\nstderr: {proc.stderr[:2000]}"
        )
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"command did not return JSON: {' '.join(args)}\n{proc.stdout[:2000]}"
        ) from exc
    if payload.get("ok") is False:
        raise RuntimeError(f"tool reported failure: {payload}")
    return payload


def main() -> int:
    binary = find_binary()
    doctor = run_json(binary, "doctor", "--json")
    if not doctor.get("ok"):
        raise RuntimeError("doctor check failed")

    with tempfile.TemporaryDirectory(prefix="aireal-cad-smoke-") as tmp:
        work = Path(tmp)
        created = run_json(
            binary, "eval", "--code", JS_CREATE, "--json", cwd=work
        )
        drawing = work / "smoke-plate.dxf"
        if not drawing.exists() or drawing.stat().st_size == 0:
            raise RuntimeError("created drawing is missing or empty")

        inspected = run_json(binary, "inspect", str(drawing), "--json", cwd=work)
        bbox = inspected.get("inspect", inspected).get("bbox", {})
        width = float(bbox.get("width", 0))
        height = float(bbox.get("height", 0))
        if abs(width - 120.0) > 1e-6 or abs(height - 80.0) > 1e-6:
            raise RuntimeError(f"unexpected bbox {width} x {height}; expected 120 x 80")

        measured = run_json(binary, "measure", str(drawing), "--json", cwd=work)
        by_layer = {item.get("layer"): item for item in measured.get("by_layer", [])}
        if by_layer.get("HOLES", {}).get("entity_count") != 2:
            raise RuntimeError("expected exactly two circle entities on HOLES layer")

        preview = work / "smoke-plate.png"
        rendered = run_json(
            binary,
            "render",
            str(drawing),
            "-o",
            str(preview),
            "--grid",
            "--max-px",
            "1200",
            "--max-kb",
            "100",
            "--json",
            cwd=work,
        )
        if not preview.exists() or preview.stat().st_size == 0:
            raise RuntimeError("rendered preview is missing or empty")

        audit = run_json(
            binary, "audit", str(drawing), "--domain", "mcad", "--json", cwd=work
        )
        health = audit.get("health", {})

        summary = {
            "ok": True,
            "binary": binary,
            "version": doctor.get("version"),
            "created_entities": created.get("result", {}).get("entities_created"),
            "bbox": {"width": width, "height": height},
            "hole_count": by_layer.get("HOLES", {}).get("entity_count"),
            "preview": {
                "path": rendered.get("out_path"),
                "size_kb": rendered.get("size_kb"),
                "degraded": rendered.get("degraded"),
                "degraded_reasons": rendered.get("degraded_reasons", []),
            },
            "audit": {
                "status": health.get("status"),
                "critical_count": health.get("critical_count"),
                "warning_count": health.get("warning_count"),
                "info_count": health.get("info_count"),
            },
        }
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2), file=sys.stderr)
        raise SystemExit(1)
