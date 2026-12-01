from pathlib import Path

from mcp_server import list_motifs, retrieve_svg, search_motifs


def main() -> None:
    print("Testing MCP tool functions directly before launching an MCP client...")

    listed = list_motifs()
    print(f"Motif count: {listed['count']}")

    searched = search_motifs("flower motif in bloom", limit=3)
    print("Top matches:")
    for item in searched["matches"]:
        print(f"  {item['motif_id']} | score={item['score']}")

    if not searched["matches"]:
        raise RuntimeError("No ontology match was returned")

    selected = searched["matches"][0]["motif_id"]
    retrieved = retrieve_svg(selected)
    svg_path = Path(retrieved["selected_svg"])
    if not svg_path.is_file():
        raise RuntimeError(f"Retrieved SVG does not exist: {svg_path}")

    print(f"Retrieved motif: {selected}")
    print(f"Selected SVG: {svg_path}")
    print(f"Run directory: {retrieved['run_directory']}")
    print("Step 2 smoke test passed.")


if __name__ == "__main__":
    main()
