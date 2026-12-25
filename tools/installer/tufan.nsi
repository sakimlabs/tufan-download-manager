; Tufan Download Manager's Windows installer, NSIS edition.
;
; The release installer is the Inno Setup one (tufan.iss, built on Windows by
; build.ps1 / the Release workflow). This script builds an equivalent
; per-user installer with makensis, which also runs on Linux, so a Windows
; installer can be produced from a cross-built (x86_64-pc-windows-gnu) tree:
;
;   python3 tools/installer/check-windows-dlls.py \
;           target/x86_64-pc-windows-gnu/release
;   makensis -DAppVersion=1.1.4 -DBin=target/x86_64-pc-windows-gnu/release \
;            tools/installer/tufan.nsi
;
; The check comes first: it fails when a program imports a DLL that is
; neither part of Windows nor bundled below, which is how an installer that
; could not start on a clean PC ("libgcc_s_seh-1.dll was not found") shipped.
;
; Output: target/dist/Tufan Download Manager <version> Setup.exe (the name the
; app's Update now looks for). Publisher: Md. Sakim.
; https://sakim.xyz/tufan-download-manager/

Unicode True
!include "MUI2.nsh"
!include "LogicLib.nsh"

!ifndef AppVersion
  !define AppVersion "1.1.4"
!endif
!ifndef Bin
  !define Bin "..\..\target\release"
!endif
!define AppName "Tufan Download Manager"
!define Root "..\.."

Name "${AppName} ${AppVersion}"
OutFile "${Root}\target\dist\Tufan Download Manager ${AppVersion} Setup.exe"
; Per-user install, no administrator rights needed.
InstallDir "$LOCALAPPDATA\Programs\${AppName}"
InstallDirRegKey HKCU "Software\TufanDownloadManager" "InstallDir"
RequestExecutionLevel user
SetCompressor /SOLID lzma
BrandingText "Md. Sakim - https://sakim.xyz/tufan-download-manager/"

VIProductVersion "${AppVersion}.0"
VIAddVersionKey "ProductName" "${AppName}"
VIAddVersionKey "CompanyName" "Md. Sakim"
VIAddVersionKey "FileDescription" "${AppName} setup"
VIAddVersionKey "FileVersion" "${AppVersion}"
VIAddVersionKey "LegalCopyright" "Copyright (C) 2026 Md. Sakim"

!define MUI_ICON "${Root}\crates\app\assets\icons\app\tufan.ico"
!define MUI_UNICON "${Root}\crates\app\assets\icons\app\tufan.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\tufandownloadmanager.exe"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Install"
  SetOutPath "$INSTDIR"
  File "${Bin}\tufandownloadmanager.exe"
  File "${Bin}\tufandownloadmanager-nmhost.exe"
  File "${Bin}\tufandownloadmanager-cli.exe"
  File "${Bin}\tufandownloadmanager-mcp.exe"
  ; The GNU runtimes a windows-gnu cross-build needs beside the programs
  ; (tools/installer/build-windows-gnu.sh copies them into the build tree;
  ; an MSVC build has none of these files and every line is skipped).
  ; All of them are listed because libstdc++-6.dll on its own is not
  ; enough: it loads libgcc_s_seh-1.dll, which (in its posix variant)
  ; loads libwinpthread-1.dll, and an installer that shipped only the
  ; first failed on a clean PC with "libgcc_s_seh-1.dll was not found".
  ; tools/installer/check-windows-dlls.py verifies that no program in the
  ; build tree imports a non-system DLL that is not bundled here.
  File /nonfatal "${Bin}\libstdc++-6.dll"
  File /nonfatal "${Bin}\libgcc_s_seh-1.dll"
  File /nonfatal "${Bin}\libgcc_s_dw2-1.dll"
  File /nonfatal "${Bin}\libwinpthread-1.dll"
  ; The extension: Chromium manual install (no Chromium store), Firefox
  ; (also on addons.mozilla.org), and the single zip for every browser.
  File "${Root}\target\extension\Tufan Download Manager Browser Extension.zip"
  File "${Root}\target\extension\Tufan Download Manager ${AppVersion} Browser Extensions.zip"
  SetOutPath "$INSTDIR\extension\chromium"
  File /r "${Root}\target\extension\chromium\*.*"
  SetOutPath "$INSTDIR\extension"
  File "/oname=Tufan-Firefox-Extension.xpi" "${Root}\target\extension\tufan-firefox.xpi"
  SetOutPath "$INSTDIR"
  File "/oname=LICENSE.txt" "${Root}\LICENSE"
  File "/oname=ATTRIBUTION.txt" "${Root}\ATTRIBUTION.md"

  ; Browser integration: register the native messaging host for Chrome, Edge,
  ; Brave, Opera, Vivaldi, Chromium and Firefox (per-user registry entries).
  ExecWait '"$INSTDIR\tufandownloadmanager-nmhost.exe" --register'

  WriteRegStr HKCU "Software\TufanDownloadManager" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager" \
    "DisplayName" "${AppName}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager" \
    "DisplayVersion" "${AppVersion}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager" \
    "Publisher" "Md. Sakim"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager" \
    "URLInfoAbout" "https://sakim.xyz/tufan-download-manager/"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager" \
    "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager" \
    "DisplayIcon" "$INSTDIR\tufandownloadmanager.exe"

  CreateDirectory "$SMPROGRAMS\${AppName}"
  CreateShortcut "$SMPROGRAMS\${AppName}\${AppName}.lnk" "$INSTDIR\tufandownloadmanager.exe"
  CreateShortcut "$DESKTOP\${AppName}.lnk" "$INSTDIR\tufandownloadmanager.exe"

  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  ExecWait '"$INSTDIR\tufandownloadmanager-nmhost.exe" --unregister'
  Delete "$SMPROGRAMS\${AppName}\${AppName}.lnk"
  RMDir "$SMPROGRAMS\${AppName}"
  Delete "$DESKTOP\${AppName}.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\TufanDownloadManager"
  DeleteRegKey HKCU "Software\TufanDownloadManager"
  RMDir /r "$INSTDIR"
SectionEnd
