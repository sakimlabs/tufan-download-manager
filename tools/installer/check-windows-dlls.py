#!/usr/bin/env python3
"""Fail if a shipped Windows program imports a DLL that will not be there.

Every .exe (and .dll) in the given folder is read as a PE file and its import
table is walked, recursively through the DLLs that sit beside it. An import is
satisfied when it is a Windows system DLL or when a file with that name is in
the same folder -- the folder the installer puts everything in. Anything else
is a program that will not start on a clean PC ("libgcc_s_seh-1.dll was not
found"), so the build stops here instead of shipping it.

Usage: python3 tools/installer/check-windows-dlls.py <folder> [<folder> ...]
Exit status 0 when every import resolves, 1 otherwise.
"""

import struct
import sys
from pathlib import Path

# DLLs that ship with Windows itself (System32 / SysWOW64), lower-case.
# api-ms-win-* and ext-ms-win-* API-set forwarders are matched by prefix.
SYSTEM_DLLS = {
    "advapi32.dll", "bcrypt.dll", "bcryptprimitives.dll", "cabinet.dll",
    "cfgmgr32.dll", "combase.dll", "comctl32.dll", "comdlg32.dll",
    "crypt32.dll", "cryptbase.dll", "cryptsp.dll", "dbghelp.dll",
    "dcomp.dll", "dwrite.dll", "dwmapi.dll", "dxgi.dll", "gdi32.dll",
    "gdi32full.dll", "imm32.dll", "iphlpapi.dll", "kernel32.dll",
    "kernelbase.dll", "mscoree.dll", "msvcrt.dll", "ncrypt.dll",
    "ntdll.dll", "ole32.dll", "oleaut32.dll", "opengl32.dll",
    "powrprof.dll", "propsys.dll", "psapi.dll", "rpcrt4.dll",
    "sechost.dll", "setupapi.dll", "shell32.dll", "shlwapi.dll",
    "ucrtbase.dll", "uiautomationcore.dll", "user32.dll", "userenv.dll",
    "uxtheme.dll", "version.dll", "winhttp.dll", "winmm.dll",
    "winspool.drv", "wintrust.dll", "ws2_32.dll", "wtsapi32.dll",
}


def is_system(name: str) -> bool:
    name = name.lower()
    return (
        name in SYSTEM_DLLS
        or name.startswith("api-ms-win-")
        or name.startswith("ext-ms-win-")
    )


def imported_dlls(path: Path) -> list[str]:
    """The DLL names in a PE file's import directory (stdlib only)."""
    data = path.read_bytes()
    if data[:2] != b"MZ":
        raise ValueError(f"{path}: not a PE file")
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe:pe + 4] != b"PE\0\0":
        raise ValueError(f"{path}: not a PE file")
    sections = struct.unpack_from("<H", data, pe + 6)[0]
    optional_size = struct.unpack_from("<H", data, pe + 20)[0]
    optional = pe + 24
    magic = struct.unpack_from("<H", data, optional)[0]
    # Data directories follow the optional header's fixed part: 96 bytes for
    # PE32, 112 for PE32+. The import table is directory entry 1.
    directories = optional + (112 if magic == 0x20B else 96)
    import_rva, _ = struct.unpack_from("<II", data, directories + 8)
    if import_rva == 0:
        return []

    section_table = optional + optional_size
    spans = []
    for i in range(sections):
        off = section_table + i * 40
        virtual_size, virtual_addr, raw_size, raw_ptr = struct.unpack_from(
            "<IIII", data, off + 8
        )
        spans.append((virtual_addr, max(virtual_size, raw_size), raw_ptr))

    def to_offset(rva: int) -> int:
        for virtual_addr, size, raw_ptr in spans:
            if virtual_addr <= rva < virtual_addr + size:
                return raw_ptr + (rva - virtual_addr)
        raise ValueError(f"{path}: RVA {rva:#x} is outside every section")

    def c_string(offset: int) -> str:
        end = data.index(b"\0", offset)
        return data[offset:end].decode("ascii", "replace")

    names = []
    entry = to_offset(import_rva)
    while True:
        fields = struct.unpack_from("<IIIII", data, entry)
        if fields == (0, 0, 0, 0, 0):
            return names
        names.append(c_string(to_offset(fields[3])))
        entry += 20


def check(folder: Path) -> list[str]:
    """Unresolved imports in one folder, as 'program -> dll' lines."""
    programs = sorted(
        p for p in folder.iterdir() if p.suffix.lower() in (".exe", ".dll")
    )
    beside = {p.name.lower(): p for p in programs}
    problems = []

    def walk(path: Path, chain: str, seen: set) -> None:
        if path.name.lower() in seen:
            return
        seen.add(path.name.lower())
        for dll in imported_dlls(path):
            if is_system(dll):
                continue
            bundled = beside.get(dll.lower())
            if bundled is None:
                problems.append(f"{chain} -> {dll} (not a system DLL, not bundled)")
            else:
                walk(bundled, f"{chain} -> {dll}", seen)

    for program in programs:
        if program.suffix.lower() == ".exe":
            walk(program, program.name, set())
    return problems


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        return 2
    failed = False
    for arg in argv:
        folder = Path(arg)
        problems = check(folder)
        if problems:
            failed = True
            print(f"{folder}: unresolved DLL imports:")
            for problem in problems:
                print(f"  {problem}")
        else:
            print(f"{folder}: every imported DLL is a system DLL or bundled")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
