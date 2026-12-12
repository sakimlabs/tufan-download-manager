# Tufan Download Manager — Icon Pack v2

All assets are regenerated from the supplied approved 1024×1024 RGBA master icon.

## Contents

- `master-icon-1024.png`: original master artwork.
- `windows/tufan.ico`: multi-resolution Windows ICO (16, 20, 24, 32, 40, 48, 64, 128, 256).
- `windows/png/`: Windows PNG exports for resource/build pipelines.
- `png/`: general square PNG sizes (16 through 1024).
- `browser-extension/icons/`: Chrome/Edge/Chromium/Firefox icons (16, 32, 48, 128).
- `browser-extension/manifest-icons-snippet.json`: reference only; merge into the existing manifest.
- `linux/hicolor/`: Linux hicolor application icons (16 through 512).
- `design-preview.png`: supplied design preview.

## Important integration rules

1. Use `windows/tufan.ico` for the Windows executable resource and installer icon.
2. Use the Linux `hicolor` PNGs for desktop integration; keep the application desktop-file name and app ID unchanged.
3. Use the browser PNGs in the existing extension manifest.
4. Do not replace the complete browser manifest with the snippet. Merge only the icon fields.
5. Preserve the existing Chromium manifest public key and extension ID, Firefox ID, permissions, service worker, version, product name, bundle IDs, and Native Messaging configuration.
6. Check runtime window icon, executable resource, installer icon, Start Menu shortcut, desktop shortcut, and taskbar icon separately.
7. Windows may cache old icons. Verify with a clean install and refreshed shortcuts before concluding that the asset did not change.

All resized PNGs use high-quality Lanczos resampling from the 1024px master. The ICO contains multiple embedded resolutions.
