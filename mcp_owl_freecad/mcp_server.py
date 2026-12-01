from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from freecad_bridge import FreeCADBridge
from owl_asset_service import OwlAssetService

SERVER_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SERVER_DIR.parent

service = OwlAssetService(REPOSITORY_ROOT)
freecad = FreeCADBridge(REPOSITORY_ROOT)
mcp = FastMCP("Ainu Motif OWL Resource Server")


@mcp.tool()
def list_motifs() -> dict[str, Any]:
    """List all Ainu motif individuals stored in the populated OWL ontology."""
    motifs = service.list_motifs()
    return {"source": str(service.owl_path), "count": len(motifs), "motifs": motifs}


@mcp.tool()
def search_motifs(requirement: str, limit: int = 5) -> dict[str, Any]:
    """Search the OWL ontology for motifs matching a natural-language requirement.

    Returned context is evidence read directly from the OWL file. The function
    does not use motifs_data.json.
    """
    clean_requirement = requirement.strip()
    if not clean_requirement:
        raise ValueError("requirement must not be empty")
    safe_limit = max(1, min(int(limit), 13))
    matches = service.find_motifs_by_text(clean_requirement)[:safe_limit]
    return {
        "source": str(service.owl_path),
        "requirement": clean_requirement,
        "match_count": len(matches),
        "matches": matches,
    }


@mcp.tool()
def retrieve_svg(motif_id: str) -> dict[str, Any]:
    """Follow OWL links, extract the motif CAD-asset ZIP into a timestamped
    run folder, and return the selected SVG path.
    """
    clean_id = motif_id.strip()
    if not clean_id:
        raise ValueError("motif_id must not be empty")
    result = service.extract_svg(clean_id)
    payload = asdict(result)
    payload["ontology_source"] = str(service.owl_path)
    payload["status"] = "success"
    return payload


@mcp.tool()
def retrieve_and_import_svg(motif_id: str, timeout_seconds: float = 15.0) -> dict[str, Any]:
    """Retrieve a motif SVG from the OWL-linked CAD package and request its
    import into the currently running FreeCAD desktop session.

    The FreeCAD bridge macro must already be running. The tool waits briefly
    for FreeCAD to report success or failure.
    """
    clean_id = motif_id.strip()
    if not clean_id:
        raise ValueError("motif_id must not be empty")

    asset = service.extract_svg(clean_id)
    queued = freecad.submit_import(asset.selected_svg, clean_id)
    result = freecad.wait_for_result(queued["request_id"], timeout_seconds)
    return {
        "ontology_source": str(service.owl_path),
        "motif_id": clean_id,
        "archive_path": asset.archive_path,
        "selected_svg": asset.selected_svg,
        "run_directory": asset.run_directory,
        "bridge_request": queued,
        "freecad_result": result,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
