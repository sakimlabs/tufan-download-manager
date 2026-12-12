# Tufan Download Manager — Icon Pack Source Files

This directory contains the original, editable source files for the Tufan Download Manager icon pack (v2).

## Overview

All assets were regenerated from the supplied approved 1024×1024 RGBA master icon using high-quality Lanczos resampling.

## Directory Structure

```
art/source-icons/
├── original-icon-pack.zip     # Original ZIP archive (preserved)
├── SOURCE_README.md           # This file
├── README.md                  # Original pack documentation
├── HERMES_INTEGRATION_PROMPT.md  # Integration instructions
├── master/                    # Master artwork and preview
│   ├── master-icon-1024.png   # 1024×1024 RGBA master icon (source)
│   └── design-preview.png     # Design preview image
├── png/                       # General PNG exports (16-1024px)
│   ├── 16x16.png              # 16×16 pixels
│   ├── 20x20.png              # 20×20 pixels
│   ├── 24x24.png              # 24×24 pixels
│   ├── 32x32.png              # 32×32 pixels
│   ├── 40x40.png              # 40×40 pixels
│   ├── 48x48.png              # 48×48 pixels
│   ├── 64x64.png              # 64×64 pixels
│   ├── 128x128.png            # 128×128 pixels
│   ├── 256x256.png            # 256×256 pixels
│   ├── 512x512.png            # 512×512 pixels
│   └── 1024x1024.png          # 1024×1024 pixels
├── windows/                   # Windows-specific icons
│   ├── tufan.ico              # Multi-resolution Windows ICO
│   └── png/                   # PNG exports for Windows resources
│       ├── 16x16.png          # 16×16 pixels
│       ├── 20x20.png          # 20×20 pixels
│       ├── 24x24.png          # 24×24 pixels
│       ├── 32x32.png          # 32×32 pixels
│       ├── 40x40.png          # 40×40 pixels
│       ├── 48x48.png          # 48×48 pixels
│       ├── 64x64.png          # 64×64 pixels
│       ├── 128x128.png        # 128×128 pixels
│       ├── 256x256.png        # 256×256 pixels
│       ├── 512x512.png        # 512×512 pixels
│       └── 1024x1024.png      # 1024×1024 pixels
├── linux/                     # Linux hicolor theme icons
│   └── hicolor/               # XDG hicolor theme structure
│       └── <size>x<size>/apps/
│           ├── 16x16/         # tufan-download-manager.png
│           ├── 24x24/         # tufan-download-manager.png
│           ├── 32x32/         # tufan-download-manager.png
│           ├── 48x48/         # tufan-download-manager.png
│           ├── 64x64/         # tufan-download-manager.png
│           ├── 128x128/       # tufan-download-manager.png
│           └── 256x256/       # tufan-download-manager.png
│           └── 512x512/       # tufan-download-manager.png
└── browser-extension/         # Browser extension icons
    ├── manifest-icons-snippet.json  # Icon reference for manifest
    └── icons/
        ├── icon16.png         # 16×16 pixels
        ├── icon32.png         # 32×32 pixels
        ├── icon48.png         # 48×48 pixels
        └── icon128.png        # 128×128 pixels
```

## Icon Sizes Summary

### Windows
- **ICO**: `tufan.ico` contains embedded PNG images at: 16, 20, 24, 32, 40, 48, 64, 128, 256 pixels
- **PNG exports**: Same sizes as above for build pipeline

### Linux (hicolor theme)
- 16×16, 24×24, 32×32, 48×48, 64×64, 128×128, 256×256, 512×512
- File naming: `tufan-download-manager.png`

### Browser Extension
- 16×16, 32×32, 48×48, 128×128 pixels
- File naming: `icon16.png`, `icon32.png`, `icon48.png`, `icon128.png`

## Regeneration

To regenerate these icons from the master source:

1. **Prerequisite**: Image editing software (Photoshop, GIMP, Affinity Designer, etc.) that supports:
   - PNG export with alpha channel
   - ICO creation with multiple embedded resolutions
   - High-quality downsampling (Lanczos or similar)

2. **From master-icon-1024.png**, export to all required sizes using Lanczos resampling.

3. **Windows ICO creation**:
   - Embed each PNG resolution (16, 20, 24, 32, 40, 48, 64, 128, 256) into a single .ico file
   - Use tools like `png2ico`, ImageMagick, or dedicated icon editors

4. **Linux hicolor structure**:
   - Copy appropriate size PNGs to `linux/hicolor/<size>x<size>/apps/tufan-download-manager.png`

5. **Browser extension**:
   - Use the icon naming convention: `icon16.png`, `icon32.png`, `icon48.png`, `icon128.png`

## Integration Notes

See `README.md` for integration rules and `HERMES_INTEGRATION_PROMPT.md` for detailed Hermes task instructions.

### Key Points
1. Use `windows/tufan.ico` for Windows executable resource and installer icon
2. Use Linux `hicolor` PNGs for desktop integration
3. Merge browser icon paths into existing extension manifests (don't replace entire manifest)
4. Preserve existing extension IDs and public keys
5. Do not overwrite working application assets

## File Verification

All checksums verified during preservation. See the git commit for detailed SHA256 hashes.

## License

See project LICENSE file. Icons are provided under the same license as the Tufan Download Manager project.