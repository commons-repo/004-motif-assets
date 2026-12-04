# Digital Asset Coordinate and Unit Convention

The digital assets in this collection follow the convention below.

- **Coordinate frame:** Cartesian.
- **Origin convention:** The lower-left bound of the rendered geometry is placed at or near `(0, 0)`.
- **Axis directions:** Positive `x` points right, positive `y` points up, and positive `z` extends upward from the base plane.
- **Unit:** One rendering coordinate unit is interpreted as one millimetre (`1 unit = 1 mm`).
- **3D base plane:** Three-dimensional assets begin at or near `z = 0`.
- **Source point data:** The ordered point files remain unchanged. During OpenSCAD rendering, the complete asset is translated as one geometry so that its lower-left rendered bound is placed at or near `(0, 0)`. For path-based assets, the placement accounts for half of the specified path width because the point coordinates define the path centerline. For assets comprising multiple point sets, one common translation is applied to all sets so that their relative positions are preserved.

## File Formats

- **SVG:** Width and height are declared in millimetres.
- **DXF:** Millimetres are declared using `$INSUNITS = 4`.
- **3MF:** The model unit is declared as millimetres.
- **STL and OBJ:** These formats do not reliably store physical-unit metadata. Their coordinate values are interpreted in millimetres under this collection-wide convention.

Minor deviations from zero may occur because of export precision and tessellation.