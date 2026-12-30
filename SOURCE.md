# Source architecture

## Canonical design
- `source/regular-original/source/design.py`: original manually constructed centerline Bézier paths and accent designs.
- `source/regular-original/source/build.py`: original Regular-generation pipeline using the Inkscape CLI and FontTools.
- `source/regular-original/ConvuiOrganic-Regular.ufo/`: approved editable cubic format.
- `source/regular-original/features.fea`: OpenType layout feature source.
- `source/ConvuiOrganic-Regular.ttf` and `source/ConvuiOrganic-Regular.otf`: exact approved input outlines for the compatible weight family, with OFL metadata.

The weight pipeline uses `source/build_family.py` and keeps the point topology compatible with the approved Regular. It applies controlled offsets, contour cleanup and optical corrections to diacritics. The masters are generated as editable UFOs and TTFs, and the Designspace files point to the generated masters.

## Editing

For design work in the approved Regular, open the original UFO in a compatible font editor. For parametric changes, edit `design.py` or the weight generator. The original build script can regenerate the Regular in an isolated subfolder using Inkscape:

```bash
python source/regular-original/source/build.py
```

The refreshed candidate is written to `source/regular-original/fonts/`. Inspect and validate it, then intentionally promote a new approved pair of Regular inputs and its feature source before rebuilding the whole family. Do not overwrite the approved inputs automatically. Direct changes to generated weight masters are not automatically imported by the parametric build.

## QA
Use `python source/validate_family.py` after the family build. Pillow with RAQM is needed for shaping tests. Brotli support is needed for WOFF2. The original Inkscape-based centerline pipeline is optional for normal family builds.

The generated binaries and editable masters are licensed under OFL 1.1. Retain the license and Reserved Font Name in distributions, and follow the OFL when naming derivatives.
