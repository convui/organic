<div align="center">

<img src="proof/ConvuiOrganic-README-Cover.png" alt="Convui Organic — geometric sans-serif type family, with sample Latin letters and Portuguese diacritics" width="100%">

# Convui Organic

**An original open-source type family for digital interfaces.**

[Download fonts](fonts/) · [Type specimens](#specimens) · [Web usage](#web-usage) · [Contribute](CONTRIBUTING.md)

`v0.2.1` · `SIL OFL 1.1` · `8 weights` · `Variable font`

</div>

## About

Convui Organic is an independently designed geometric sans-serif developed as part of the [Convui](https://github.com/convui) project. Rounded terminals, fluid curves and carefully drawn letterforms establish a visual language that is approachable without sacrificing clarity.

The family started with an original Regular weight and grew into a compatible system of eight weights. No existing typeface was used as its design foundation. Although born alongside Convui, it is a standalone font suitable for websites, applications, brand identities and experimental typography.

## Specimens

![Convui Organic family showing eight weights from Thin to ExtraBold](proof/ConvuiOrganic-Family-Specimen.png)

[Reading specimen — 12 to 96 px](proof/ConvuiOrganic-Reading-Specimen.png) · [Refined nv ligature — before and after](proof/ConvuiOrganic-NV-Refinement.png)

Want to try your own text? Download or clone the repository and open [proof.html](proof.html) in your browser. The offline type lab includes adjustable weight, size, ligatures, kerning, tabular numerals and light/dark backgrounds.

## Family

| Weight | Style |
| :--- | :--- |
| 100 | Thin |
| 200 | ExtraLight |
| 300 | Light |
| 400 | Regular |
| 500 | Medium |
| 600 | SemiBold |
| 700 | Bold |
| 800 | ExtraBold |

- **Variable:** TTF and WOFF2 with a continuous `wght` axis from 100 to 800.
- **Static:** eight styles in TTF, CFF OTF and WOFF2.
- **Coverage:** 373 glyphs, 351 encoded Unicode characters; printable ASCII, printable Latin-1 and complete Latin Extended-A.
- **OpenType:** standard and discretionary ligatures, tabular numerals, accent composition and initial kerning.
- **Portuguese:** native coverage of letters and diacritics, including á, à, â, ã, é, ê, í, ó, ô, õ, ú and ç.

The font does not require the Convui UI library.

## Get the fonts

| Use case | Recommended format |
| :--- | :--- |
| Websites and applications | [Variable WOFF2](fonts/ConvuiOrganic-Variable.woff2) |
| Desktop, design and prototyping | [Variable TTF](fonts/ConvuiOrganic-Variable.ttf) |
| Fixed weights and compatibility | [Static font files](fonts/) |

Install either the variable TTF or the static TTF/OTF styles. Installing duplicate formats of the same family may cause conflicts. Include [OFL.txt](OFL.txt) when redistributing the fonts.

## Web usage

Copy the variable WOFF2 file into your project's assets and declare it in CSS:

```css
@font-face {
  font-family: "Convui Organic";
  src: url("./fonts/ConvuiOrganic-Variable.woff2") format("woff2");
  font-weight: 100 800;
  font-style: normal;
  font-display: swap;
}

:root {
  font-family: "Convui Organic", sans-serif;
}
```

For fixed weights, use the provided [static.css](fonts/static.css). A ready-to-use [variable.css](fonts/variable.css) is available as well.

### Optional OpenType features

```css
.display {
  font-variant-ligatures: common-ligatures discretionary-ligatures;
}

.numeric {
  font-variant-numeric: tabular-nums;
}
```

Discretionary ligatures are opt-in, including the refined `nv` ligature. Keep them disabled for the approved Convui wordmark.

## Build from source

The original Bézier design, editable cubic UFO, Regular font inputs and the compatible weight generator are included in [source/](source/).

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

python source/build_family.py
python source/validate_family.py
python source/specimen_family.py
python source/specimen_readme.py
```

The build generates the 26 distribution fonts, eight editable UFO masters and both TTF and UFO Designspace files. Generated masters are not tracked in Git; regenerate them locally. See [SOURCE.md](SOURCE.md) for the source architecture and editing workflow.

## Development status

Convui Organic is in active development. Version 0.2.1 refines the discretionary `nv` ligature without altering the remaining glyph outlines or advances.

Local validation covers Portuguese NFC/NFD text, character coverage, kerning, OpenType features, six reading sizes, 29 variable-axis positions and all nine WOFF2 files. See the [validation report](proof/validation.json).

Before a mature release, the family still needs exhaustive optical kerning, manual hinting, broader mark-positioning work and cross-platform application/browser testing. Italic and monospace variants are not included.

See the [changelog](CHANGELOG.md) for version history.

## Contributing

Found a glyph, spacing or rendering issue? [Open an issue](https://github.com/convui/organic/issues/new) with a reproducible sample.

Design and code contributions are welcome via pull requests. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [MAINTAINERS.md](MAINTAINERS.md). All contributions are reviewed by the project maintainer.

## License

Convui Organic is licensed under the [SIL Open Font License 1.1](OFL.txt), with the Reserved Font Name **Convui Organic**.

Free to use, embed, modify and redistribute under the conditions of the OFL.

Copyright © 2026 The Convui Project Authors.
