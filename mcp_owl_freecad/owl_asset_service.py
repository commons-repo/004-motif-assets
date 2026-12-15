from __future__ import annotations

import json
import re
import shutil
import zipfile
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from rdflib import Graph, Namespace, RDF, URIRef

NS = Namespace("https://commons-repo.github.io/004-motif-assets/ainu_motifs_complete.owl#")

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "in", "into", "is", "it", "of", "on", "or", "that", "the", "this",
    "to", "used", "using", "with", "motif", "motifs", "design", "resource",
    "find", "show", "give", "need", "want", "suitable"
}


@dataclass(frozen=True)
class AssetResult:
    motif_id: str
    resource_uri: str
    archive_path: str
    run_directory: str
    extracted_directory: str
    selected_svg: str
    all_svg_files: list[str]


def _local_name(value: URIRef) -> str:
    text = str(value)
    return text.rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def _humanize_identifier(text: str) -> str:
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return text.replace("_", " ").replace("-", " ")


def _safe_component(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._()-]+", "_", text).strip("._")
    return cleaned or "run"


def _tokens(text: str) -> list[str]:
    return [
        token.casefold()
        for token in re.findall(r"[A-Za-z0-9]+", _humanize_identifier(text))
        if len(token) > 2 and token.casefold() not in STOP_WORDS
    ]


def _safe_extract(archive: zipfile.ZipFile, destination: Path) -> None:
    destination = destination.resolve()
    for member in archive.infolist():
        target = (destination / member.filename).resolve()
        if destination != target and destination not in target.parents:
            raise ValueError(f"Unsafe ZIP member path: {member.filename}")
    archive.extractall(destination)


class OwlAssetService:
    def __init__(self, repository_root: Path | str):
        self.repository_root = Path(repository_root).resolve()
        self.owl_path = self.repository_root / "ainu_motifs_complete.owl"
        self.runs_root = self.repository_root / "mcp_runs"
        if not self.owl_path.is_file():
            raise FileNotFoundError(f"OWL file not found: {self.owl_path}")
        self.graph = Graph()
        self.graph.parse(self.owl_path, format="xml")

    def list_motifs(self) -> list[str]:
        motifs = {
            _local_name(subject)
            for subject in self.graph.subjects(RDF.type, NS.AinuMotif)
        }
        return sorted(motifs, key=str.casefold)

    def get_context_text(self, motif_id: str) -> list[str]:
        motif = NS[motif_id]
        values: list[str] = []
        for context in self.graph.objects(motif, NS.hasContext):
            for predicate in (
                NS.culturalMeaning,
                NS.compositionalDescription,
                NS.historicalSignificance,
            ):
                values.extend(str(value) for value in self.graph.objects(context, predicate))
        return values

    def _is_subclass_of(self, candidate: URIRef, parent: URIRef) -> bool:
        """Return True when candidate equals or transitively subclasses parent."""
        if candidate == parent:
            return True
        visited: set[URIRef] = set()
        frontier = [candidate]
        while frontier:
            current = frontier.pop()
            if current in visited:
                continue
            visited.add(current)
            for superclass in self.graph.objects(current, Namespace("http://www.w3.org/2000/01/rdf-schema#").subClassOf):
                if superclass == parent:
                    return True
                if isinstance(superclass, URIRef):
                    frontier.append(superclass)
        return False

    def get_semantic_classifications(self, motif_id: str) -> dict[str, list[str]]:
        motif = NS[motif_id]
        classifications: dict[str, set[str]] = {
            "types": set(),
            "compositional_categories": set(),
            "geometries": set(),
        }

        for motif_type in self.graph.objects(motif, RDF.type):
            local = _local_name(motif_type)
            if local != "AinuMotif":
                classifications["types"].add(local)

        # The populated ontology links each motif to classification facet
        # individuals using characterizedBy. Each facet is then typed as a
        # CompositionalCategory subclass or a GeometricStructure subclass.
        for facet in self.graph.objects(motif, NS.characterizedBy):
            for facet_type in self.graph.objects(facet, RDF.type):
                local_type = _local_name(facet_type)
                if local_type == "NamedIndividual":
                    continue
                if self._is_subclass_of(facet_type, NS.CompositionalCategory):
                    classifications["compositional_categories"].add(local_type)
                if self._is_subclass_of(facet_type, NS.GeometricStructure):
                    classifications["geometries"].add(local_type)

        # Retain direct-rdf:type support for future ontology variants.
        for motif_type_uri in self.graph.objects(motif, RDF.type):
            local_type = _local_name(motif_type_uri)
            if local_type in {"AinuMotif", "NamedIndividual"}:
                continue
            if self._is_subclass_of(motif_type_uri, NS.CompositionalCategory):
                classifications["compositional_categories"].add(local_type)
            if self._is_subclass_of(motif_type_uri, NS.GeometricStructure):
                classifications["geometries"].add(local_type)

        return {key: sorted(values) for key, values in classifications.items()}

    def find_motifs_by_text(self, query: str) -> list[dict]:
        query_tokens = _tokens(query)
        if not query_tokens:
            return []

        results: list[dict] = []
        for motif_id in self.list_motifs():
            context = self.get_context_text(motif_id)
            classifications = self.get_semantic_classifications(motif_id)

            name_tokens = set(_tokens(motif_id))
            context_tokens = set(_tokens(" ".join(context)))
            category_tokens = set(_tokens(" ".join(classifications["compositional_categories"])))
            geometry_tokens = set(_tokens(" ".join(classifications["geometries"])))
            type_tokens = set(_tokens(" ".join(classifications["types"])))

            query_set = set(query_tokens)
            matched_name = query_set & name_tokens
            matched_context = query_set & context_tokens
            matched_category = query_set & category_tokens
            matched_geometry = query_set & geometry_tokens
            matched_type = query_set & type_tokens
            matched_all = matched_name | matched_context | matched_category | matched_geometry | matched_type
            unmatched = sorted(query_set - matched_all)

            score = (
                4 * len(matched_name)
                + 2 * len(matched_context)
                + 3 * len(matched_category)
                + 3 * len(matched_geometry)
                + 1 * len(matched_type)
            )
            if score <= 0:
                continue

            results.append({
                "motif_id": motif_id,
                "score": score,
                "matched_terms": {
                    "name": sorted(matched_name),
                    "context": sorted(matched_context),
                    "compositional_category": sorted(matched_category),
                    "geometry": sorted(matched_geometry),
                    "type": sorted(matched_type),
                },
                "unmatched_terms": unmatched,
                "classifications": classifications,
                "context": context,
            })

        return sorted(
            results,
            key=lambda item: (
                len(item["unmatched_terms"]),
                -item["score"],
                item["motif_id"].casefold(),
            ),
        )

    def _cad_archives(self, motif_id: str) -> Iterable[tuple[URIRef, Path]]:
        motif = NS[motif_id]
        if (motif, RDF.type, NS.AinuMotif) not in self.graph:
            raise KeyError(f"Motif not found in OWL: {motif_id}")
        for resource in self.graph.objects(motif, NS.hasResource):
            if (resource, RDF.type, NS.CADAsset) not in self.graph:
                continue
            for relative_path in self.graph.objects(resource, NS.resourcePath):
                archive = (self.repository_root / Path(str(relative_path))).resolve()
                try:
                    archive.relative_to(self.repository_root)
                except ValueError as exc:
                    raise ValueError(f"OWL resource path escapes repository root: {relative_path}") from exc
                yield resource, archive

    def extract_svg(self, motif_id: str) -> AssetResult:
        archives = list(self._cad_archives(motif_id))
        if not archives:
            raise FileNotFoundError(f"No CADAsset resource is linked to motif: {motif_id}")
        resource, archive = archives[0]
        if not archive.is_file():
            raise FileNotFoundError(f"CAD archive referenced by OWL does not exist: {archive}")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        run_dir = self.runs_root / f"{timestamp}_{_safe_component(motif_id)}"
        extracted_dir = run_dir / "extracted_assets"
        extracted_dir.mkdir(parents=True, exist_ok=False)

        with zipfile.ZipFile(archive, "r") as bundle:
            _safe_extract(bundle, extracted_dir)

        svg_files = sorted(extracted_dir.rglob("*.svg"), key=lambda path: str(path).casefold())
        if not svg_files:
            raise FileNotFoundError(f"No SVG file was found after extracting: {archive}")

        selected = svg_files[0]
        selected_copy = run_dir / "selected_asset.svg"
        shutil.copy2(selected, selected_copy)

        result = AssetResult(
            motif_id=motif_id,
            resource_uri=str(resource),
            archive_path=str(archive),
            run_directory=str(run_dir),
            extracted_directory=str(extracted_dir),
            selected_svg=str(selected_copy),
            all_svg_files=[str(path) for path in svg_files],
        )
        (run_dir / "run_log.json").write_text(
            json.dumps(asdict(result), indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return result
