# Semantically Connected CAD Assets from Cultural Motifs

## Overview
This repository hosts a dataset, semantic ontology, and CAD assets generated through the digitization of cultural motifs, with Ainu motifs used as the primary case. The repository is intended to foster research and education in cultural-motif digitization, semantic knowledge representation, and digital design-resource development. The shared resources support methodological reproducibility and further noncommercial academic investigation in this field.

## Digital Asset Portal
An interactive dashboard for exploring, filtering, and directly retrieving these CAD assets is actively deployed and accessible at:
[https://commons-repo.github.io/004-motif-assets/](https://commons-repo.github.io/004-motif-assets/)

## Repository Contents
The dataset includes the following components:
* **Point Representations:** Ordered coordinate datasets generated from motif references.
* **Rendering Code:** Rendering scripts utilizing OpenSCAD.
* **CAD Assets:** CAD-compatible two-dimensional (SVG, DXF) and three-dimensional (STL, OBJ, 3MF) files.
* **Semantic and Cultural Context:** Cultural meaning and context of motifs.
* **Semantic Ontology:** A custom Web Ontology Language (OWL) database mapping the non-linear relationships between motif taxonomy, cultural semantics, and the generated CAD assets.

## Project Structure
The repository is organized to separate the web deployment logic, the ontological schema, and the core motif databases:

```text
.
├── ainu_motifs_complete.owl    # Core OWL-based semantic ontology database
├── motifs_data.json            # Serialized JSON payload for the web dashboard
├── index.html                  # Dashboard UI entry point
├── app.js                      # Client-side data fetching and rendering script
├── style.css                   # Dashboard stylesheet
└── motif_database/             # Comprehensive digital asset archives
    ├── ryukyu/                 # Repository placeholder for Ryukyu motif integration
    └── ainu/                   # Traditional Ainu motif collection (13 structural instances)
        ├── Apapo-Piras(u)ke/   # Individual motif root directory
        │   ├── code/                   # OpenSCAD template and rendering scripts
        │   ├── digital_abstraction/    # Generated SVG, DXF, STL, OBJ, and 3MF files
        │   ├── point/                  # Ordered point-coordinate files (.txt)
        │   ├── preview/                # Visual rendering previews
        │   └── preview_assets/         # Sub-components for visual previews
        ├── Ayus/               
        ├── C1/ ... C6/         # Combinatorial motif instances
        ├── Heart-Shape/        
        ├── Morew/              
        ├── Sik/                
        ├── Sik-Uren-Morew/     
        └── Uren-Morew/
