# Third-party dependencies and release compliance

Status: preliminary inventory; not a redistribution clearance.

| Component | Build input | License to verify |
|---|---|---|
| Python | 3.12 | PSF |
| PySide6 / Qt / Shiboken | 6.8.3 | LGPL-3.0 / GPL / module-specific terms |
| Mutagen | 1.47.0 | GPL-2.0-or-later |
| imageio-ffmpeg | 0.6.0 | BSD-2-Clause; bundled FFmpeg separately licensed |
| FFmpeg | executable from imageio-ffmpeg | actual binary configuration required |
| PyInstaller | 6.12.0 | GPL with bootloader exception |
| Jost | downloaded from Google Fonts | SIL OFL 1.1 |
| Lucide | 0.456.0 | ISC and applicable upstream notices |

## Release gate

Before public binary distribution: record exact dependency versions and hashes, identify every shipped executable and DLL, preserve copyright and license texts, determine applicable corresponding-source and relinking obligations, and provide required source and notices with the release. Review historical Actions logs and artifacts before changing repository visibility. Do not treat a successful build as license clearance.

## Upstream references

- https://www.qt.io/development/open-source-lgpl-obligations
- https://ffmpeg.org/legal.html
- https://github.com/quodlibet/mutagen
- https://github.com/imageio/imageio-ffmpeg
- https://pyinstaller.org/en/stable/license.html
- https://github.com/lucide-icons/lucide
- https://github.com/google/fonts/tree/main/ofl/jost

The project source license has not yet been selected. This document does not grant additional rights.
