from pathlib import Path
from owl_asset_service import OwlAssetService


def show(service, query):
    print(f"\nQUERY: {query}")
    matches = service.find_motifs_by_text(query)
    for item in matches[:6]:
        print(
            f"  {item['motif_id']} | score={item['score']} | "
            f"matched={item['matched_terms']} | unmatched={item['unmatched_terms']} | "
            f"classifications={item['classifications']}"
        )
    if not matches:
        print("  No supported ontology match")


def main():
    repository_root = Path(__file__).resolve().parent.parent
    service = OwlAssetService(repository_root)
    show(service, "flower motif in bloom")
    show(service, "protective thorn motif")
    show(service, "author-composed symmetrical arrangement")


if __name__ == "__main__":
    main()
