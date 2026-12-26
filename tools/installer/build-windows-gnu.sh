#!/usr/bin/env bash
# Builds the Windows installer from Linux (or any POSIX host) by cross-compiling
# for x86_64-pc-windows-gnu and packing the result with NSIS
# (tools/installer/tufan.nsi). The release installer is the Inno Setup one
# built on Windows by build.ps1 / the Release workflow; this produces an
# equivalent per-user installer without a Windows machine.
#
#   tools/installer/build-windows-gnu.sh
#
# Output: target/dist/Tufan Download Manager <version> Setup.exe
#
# The GNU runtime DLLs are copied beside the programs and bundled by the
# installer. They are not part of Windows: the app and the CLI import
# libstdc++-6.dll, which imports libgcc_s_seh-1.dll, which (posix variant)
# imports libwinpthread-1.dll. An installer that shipped only libstdc++-6.dll
# failed on a clean PC with "libgcc_s_seh-1.dll was not found", so after
# copying, check-windows-dlls.py walks every program's imports and stops the
# build if any non-system DLL would not be installed beside it.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

target=x86_64-pc-windows-gnu
bin="target/$target/release"
gcc="${MINGW_GCC:-x86_64-w64-mingw32-gcc}"

version="$(sed -n 's/^version[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' Cargo.toml | head -n 1)"
if [ -z "$version" ]; then
  echo "no version in Cargo.toml" >&2
  exit 1
fi

# The exe's icon and version info are embedded by winresource, which drives windres
# for GNU targets. Name one explicitly when the prefixed windres is absent (a Linux
# cross-build host may only have llvm-windres): without it the build still succeeded
# but shipped an exe with no icon and no version info.
if [ -z "${WINDRES:-}" ] && ! command -v x86_64-w64-mingw32-windres >/dev/null 2>&1; then
  for candidate in llvm-windres llvm-windres-23 llvm-windres-22 llvm-windres-21; do
    if command -v "$candidate" >/dev/null 2>&1; then
      export WINDRES="$candidate"
      break
    fi
  done
fi

cargo build --release --locked --target "$target" \
  -p tufan-app -p tufan-nmhost -p tufan-cli -p tufan-mcp

# The extension packages the installer carries.
python3 tools/extension/pack.py

# The GNU runtimes, from the same toolchain that linked the programs, so the
# variants (win32/posix) match. Stripped copies: the unstripped DLLs carry
# tens of megabytes of debug info the installer does not need.
for dll in libstdc++-6.dll libgcc_s_seh-1.dll libwinpthread-1.dll; do
  src="$("$gcc" -print-file-name="$dll")"
  if [ ! -f "$src" ]; then
    echo "$dll not found through $gcc (looked for $src)" >&2
    exit 1
  fi
  cp "$src" "$bin/$dll"
  "${MINGW_STRIP:-x86_64-w64-mingw32-strip}" "$bin/$dll" || true
done

# Nothing may import a DLL that will not be installed beside it.
python3 tools/installer/check-windows-dlls.py "$bin"

# The app exe must carry its icon and version info (.rsrc): a cross-build once
# shipped without them, so shortcuts showed a blank icon.
python3 - "$bin/tufandownloadmanager.exe" <<'PYEOF'
import struct, sys
data = open(sys.argv[1], "rb").read()
pe = struct.unpack_from("<I", data, 0x3C)[0]
assert data[pe:pe + 4] == b"PE\0\0", "not a PE file"
opt = pe + 24
magic = struct.unpack_from("<H", data, opt)[0]
dirs = opt + (112 if magic == 0x20B else 96)
rsrc_rva, rsrc_size = struct.unpack_from("<II", data, dirs + 2 * 8)
if not rsrc_rva or not rsrc_size:
    sys.exit("tufandownloadmanager.exe has no .rsrc (icon/version info missing)")
print(f"icon/version resource present ({rsrc_size} bytes)")
PYEOF

mkdir -p target/dist
makensis -DAppVersion="$version" -DBin="$bin" tools/installer/tufan.nsi

echo "target/dist/Tufan Download Manager $version Setup.exe"
