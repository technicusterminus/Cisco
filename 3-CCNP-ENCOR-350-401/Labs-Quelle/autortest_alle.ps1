<#
.SYNOPSIS
  Fährt den Autorentest (pruefe_lab.py --autortest) für mehrere Repair-Labs nacheinander und schreibt einen Bericht.

.DESCRIPTION
  ACHTUNG: Der Test SCHREIBT auf die Geräte (Rücknahmen, dann Fehler wieder einbauen). Nur auf Repair-Labs nutzen,
  die du dafür gestartet hast. CML starte je Lab nur eines, sonst reicht der RAM nicht. Ein Lab nach dem Test stoppen.
  Das Kennwort liest das Skript aus CML_PASSWORD oder fragt verdeckt. Es steht in keiner Datei und im Bericht nicht.

.EXAMPLE
  .\autortest_alle.ps1 -Url https://192.168.8.200 -Benutzer tobi -Insecure -Labs 18,10,11
#>
param(
    [Parameter(Mandatory)][string]$Url,
    [Parameter(Mandatory)][int[]]$Labs,
    [string]$Benutzer = "admin",
    [switch]$Insecure,
    [string]$Bericht = (Join-Path $PSScriptRoot "autortest-bericht.txt")
)

$skript = Join-Path $PSScriptRoot "pruefe_lab.py"
if (-not $env:CML_PASSWORD) {
    $sicher = Read-Host "CML-Kennwort für $Benutzer" -AsSecureString
    $env:CML_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sicher))
}
$env:PYTHONIOENCODING = "utf-8"

$zeilen = @("Autorentest $(Get-Date -Format 'yyyy-MM-dd HH:mm') gegen $Url", "")
$ergebnis = @{}
foreach ($nr in $Labs) {
    $ziffern = "{0:D2}" -f $nr
    Write-Host "`n=== Lab $ziffern ===" -ForegroundColor Cyan
    $args = @($skript, "cml", $ziffern, $Url, "--user", $Benutzer, "--autortest", "--ausgabe")
    if ($Insecure) { $args += "--insecure" }
    $ausgabe = & python @args 2>&1 | ForEach-Object { "$_" }
    $code = $LASTEXITCODE
    $ausgabe | ForEach-Object { Write-Host $_ }
    $ergebnis[$ziffern] = $code
    $zeilen += "=== Lab $ziffern (Exit $code) ==="
    $zeilen += $ausgabe
    $zeilen += ""
}
$zeilen += "Zusammenfassung:"
foreach ($k in ($ergebnis.Keys | Sort-Object)) {
    $zeilen += ("  Lab {0}: {1}" -f $k, $(if ($ergebnis[$k] -eq 0) { "alle Prüfungen wie vorgesehen" } else { "Auffälligkeiten, siehe oben" }))
}
$zeilen | Set-Content -Path $Bericht -Encoding utf8
Write-Host "`nBericht: $Bericht" -ForegroundColor Green
Remove-Item Env:CML_PASSWORD -ErrorAction SilentlyContinue
