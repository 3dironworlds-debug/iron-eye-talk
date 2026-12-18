param(
 [Parameter(Mandatory=$true)][string]$Archive,
 [Parameter(Mandatory=$true)][string]$Sums,
 [Parameter(Mandatory=$true)][string]$FileName
)
$ErrorActionPreference="Stop"
try {
  $line = Get-Content -LiteralPath $Sums | Where-Object { $_ -match [regex]::Escape($FileName) } | Select-Object -First 1
  if (-not $line) { throw "Checksum entry not found for $FileName" }
  $expected = ($line -split '\s+')[0].Trim().ToLowerInvariant()
  $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $Archive).Hash.ToLowerInvariant()
  Write-Host "[VERIFY] Expected SHA256: $expected"
  Write-Host "[VERIFY] Actual   SHA256: $actual"
  if ($expected -ne $actual) { throw "SHA256 mismatch" }
  Write-Host "[OK] Runtime archive integrity verified."
  exit 0
} catch {
  Write-Host ("[ERROR] "+$_.Exception.Message)
  exit 1
}
