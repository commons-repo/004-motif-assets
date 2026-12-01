from pathlib import Path
from owl_asset_service import OwlAssetService


def main() -> None:
    repository_root = Path(__file__).resolve().parent.parent
    service = OwlAssetService(repository_root)

    print(f"Loaded: {service.owl_path}")
    motifs = service.list_motifs()
    print(f"Ainu motifs found: {len(motifs)}")
    print("Motifs:", ", ".join(motifs))

    query = "flower motif in bloom"
    matches = service.find_motifs_by_text(query)
    print(f"\nText search: {query!r}")
    for match in matches[:5]:
        print(f"  {match['motif_id']} | score={match['score']} | {match['context']}")

    motif_id = "Apapo-Piras(u)ke"
    result = service.extract_svg(motif_id)
    print("\nExtraction successful")
    print(f"Motif: {result.motif_id}")
    print(f"Archive: {result.archive_path}")
    print(f"Selected SVG: {result.selected_svg}")
    print(f"Run log: {Path(result.run_directory) / 'run_log.json'}")


if __name__ == "__main__":
    main()
