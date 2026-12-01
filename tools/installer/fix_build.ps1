$content = Get-Content "D:\Tufan Download Manager\WORK\Tufan-Improvements-v1.1.1\source\tools\installer\build.ps1" -Raw
$content = $content -replace "target`r`nelease", "target\release"
$content = $content -replace "target\\$target`r`nelease", "target\$target\release"
Set-Content "D:\Tufan Download Manager\WORK\Tufan-Improvements-v1.1.1\source\tools\installer\build.ps1" $content -Encoding UTF8