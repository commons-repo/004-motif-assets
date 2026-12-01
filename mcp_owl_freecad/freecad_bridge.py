from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any


class FreeCADBridge:
    def __init__(self, repository_root: Path | str):
        self.repository_root = Path(repository_root).resolve()
        self.bridge_dir = self.repository_root / "freecad_bridge"
        self.request_dir = self.bridge_dir / "requests"
        self.result_dir = self.bridge_dir / "results"
        self.request_dir.mkdir(parents=True, exist_ok=True)
        self.result_dir.mkdir(parents=True, exist_ok=True)

    def submit_import(self, svg_path: Path | str, motif_id: str) -> dict[str, Any]:
        svg = Path(svg_path).resolve()
        if not svg.is_file() or svg.suffix.lower() != ".svg":
            raise FileNotFoundError(f"SVG file does not exist: {svg}")

        request_id = f"{time.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        payload = {
            "request_id": request_id,
            "action": "import_svg",
            "motif_id": motif_id,
            "svg_path": str(svg),
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        temporary = self.request_dir / f".{request_id}.tmp"
        request_file = self.request_dir / f"{request_id}.json"
        temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(request_file)
        return {
            "status": "queued",
            "request_id": request_id,
            "request_file": str(request_file),
            "expected_result_file": str(self.result_dir / f"{request_id}.json"),
            "svg_path": str(svg),
            "motif_id": motif_id,
        }

    def wait_for_result(self, request_id: str, timeout_seconds: float = 15.0) -> dict[str, Any]:
        result_file = self.result_dir / f"{request_id}.json"
        deadline = time.time() + max(1.0, min(float(timeout_seconds), 60.0))
        while time.time() < deadline:
            if result_file.is_file():
                return json.loads(result_file.read_text(encoding="utf-8"))
            time.sleep(0.25)
        return {
            "status": "timeout",
            "request_id": request_id,
            "message": "FreeCAD did not return a result before the timeout. Confirm that the FreeCAD bridge macro is running.",
            "expected_result_file": str(result_file),
        }
