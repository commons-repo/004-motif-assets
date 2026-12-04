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
* **Digital Asset Portal:** A browser-based interface using `motifs_data.json` for human-directed exploration, filtering, preview, and resource retrieval.
* **MCP-Based Resource Access:** A local Model Context Protocol server that queries `ainu_motifs_complete.owl` directly and exposes ontology-grounded motif-search and resource-retrieval tools.
* **Conversational AI Client:** A multi-turn client using `gpt-5.6-sol` to interpret project requirements, distinguish ontology-supported criteria from application context, report matching motifs, and preserve follow-up context.
* **FreeCAD Import Bridge:** A local bridge and FreeCAD macro that transfer ontology-linked SVG resources into an open FreeCAD document after an explicit import request.
* **Setup and Regression Resources:** A Windows setup guide, pinned Python dependencies, and regression tests for OWL loading, MCP tools, search quality, and classification-aware retrieval.

## Project Structure
The repository is organized to separate the web deployment logic, the ontological schema, and the core motif databases:

```text
.
├── ainu_motifs_complete.owl                   # Populated OWL ontology and semantic source
├── motifs_data.json                           # Serialized ontology data for the web portal
├── index.html                                 # Web portal entry point
├── app.js                                     # Client-side filtering and rendering logic
├── style.css                                  # Web portal stylesheet
├── LICENSE.md                                 # Repository licence and permitted-use terms
├── README.md                                  # Repository overview and documentation
│
├── motif_database/                            # Motif resources linked through the ontology
│   ├── ryukyu/                                # Placeholder for future Ryukyu resources
│   └── ainu/                                  # Ainu motif collection
│       ├── Apapo-Piras(u)ke/
│       │   ├── code/                          # OpenSCAD rendering code
│       │   ├── digital_abstraction/           # SVG, DXF, STL, OBJ, and 3MF assets
│       │   ├── point/                         # Ordered point-coordinate files
│       │   ├── preview/                       # Resource previews
│       │   └── preview_assets/                # Preview components
│       ├── Ayus/
│       ├── C1/ ... C6/
│       ├── Heart-Shape/
│       ├── Morew/
│       ├── Sik/
│       ├── Sik-Uren-Morew/
        ├── Uren-Morew/
│       └── Coordinate and Unit Convention.md  # Shared coordinate-frame, origin, axis, and unit convention
│
├── mcp_owl_freecad/                           # MCP-based AI-assisted resource access
│   ├── guidance.txt                           # Required Windows setup and operating guide
│   ├── interactive_gpt_mcp_client.py          # Multi-turn GPT–MCP conversational client
│   ├── mcp_server.py                          # Local MCP server and exposed tools
│   ├── owl_asset_service.py                   # Direct OWL search and resource resolution
│   ├── freecad_bridge.py                      # MCP-side FreeCAD bridge interface
│   ├── FreeCAD_MCP_SVG_Bridge.FCMacro         # FreeCAD-side SVG import bridge                                    
│   ├── requirements.txt                       # Pinned Python dependencies
│   └── mcp_test_files/                        # Foundation and regression tests
│       ├── test_foundation.py
│       ├── test_mcp_tools.py
│       ├── test_search_classifications.py
│       └── test_search_quality.py
│
└── freecad_bridge/                            # Runtime exchange directories
    ├── requests/                              # Pending FreeCAD import requests
    ├── results/                               # FreeCAD import results
    └── processed/                             # Completed bridge requests
```

## MCP-Based AI-Assisted Resource Access
The repository provides an MCP-based workflow for conversational access to the ontology-connected motif resources. This workflow uses the populated OWL ontology (`ainu_motifs_complete.owl`) directly as the machine-accessible semantic source; `motifs_data.json` remains the serialized data source for the human-directed web portal.

> [!IMPORTANT]
> Before configuring or running the MCP-based AI-assisted resource-access workflow, read [`mcp_owl_freecad/guidance.txt`](mcp_owl_freecad/guidance.txt) in full. The guide provides the verified Windows setup, required software versions, OpenAI API-key configuration, FreeCAD bridge setup, execution commands, optional regression tests, and troubleshooting instructions.

The implemented workflow is:

```text
Natural-language requirement
        ↓
GPT model
        ↓
Local MCP resource-access tools
        ↓
Populated OWL ontology
        ↓
Ontology-linked CAD-asset package
        ↓
SVG extraction and FreeCAD import
```

