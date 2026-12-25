# Builds the browser extension packages (see tools/extension/pack.py, which
# does the work cross-platform; this wrapper keeps the Windows build scripts
# and CI working). No Chrome Web Store package is built: only Firefox is
# published (addons.mozilla.org, by the publisher Md. Sakim), every other
# browser installs manually from the single Browser-Extensions zip.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) { throw "python is needed to build the extension packages" }
& $py.Source (Join-Path $root "tools\extension\pack.py")
if ($LASTEXITCODE) { throw "tools/extension/pack.py failed" }
