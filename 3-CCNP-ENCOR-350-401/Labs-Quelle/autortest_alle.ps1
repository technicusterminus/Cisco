<#
.SYNOPSIS
  Vollautomatischer Autorentest: je Lab das Repair-Lab in CML importieren, starten, prüfen, stoppen und löschen.

.DESCRIPTION
  Es läuft immer nur ein Lab zugleich. Das Skript löscht nur Labs, die es selbst angelegt hat
  (Titel "Lab NN – Autortest (Repair)"). Das Kennwort liest es aus CML_PASSWORD oder fragt verdeckt.

.EXAMPLE
  .\autortest_alle.ps1 -Url https://192.168.8.200 -Benutzer tobi -Insecure -Labs 10,11,15,16,17,18
#>
param(
    [Parameter(Mandatory)][string]$Url,
    [Parameter(Mandatory)][string[]]$Labs,
    [string]$Benutzer = "admin",
    [switch]$Insecure,
    [switch]$BehaltenLab,
    [switch]$Debugausgabe
)
$env:PYTHONIOENCODING = "utf-8"
if (-not $env:CML_PASSWORD) {
    $sicher = Read-Host "CML-Kennwort für $Benutzer" -AsSecureString
    $env:CML_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sicher))
}
$argumente = @((Join-Path $PSScriptRoot "autortest_cml.py"), $Url, "--user", $Benutzer, "--labs") + (($Labs -join ",") -split "[,; ]+" | Where-Object { $_ } | ForEach-Object { "{0:D2}" -f [int]$_ })
if ($Insecure) { $argumente += "--insecure" }
if ($BehaltenLab) { $argumente += "--behalten-lab" }
if ($Debugausgabe) { $argumente += "--debug" }
try { & python @argumente } finally { Remove-Item Env:CML_PASSWORD -ErrorAction SilentlyContinue }
