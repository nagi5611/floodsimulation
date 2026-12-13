# 公式 FAQ Import-Bp 相当（PowerShell 7+）
# 用法: .\Import-MatsuyamaRiverBreach.ps1 -Project "%PROJECT%" -Csv "/workspace/projects/matsuyama-ishite-dam-breach/diovista_bundles/S01_dam_breach_instant_full_pool/river_breach_official.csv"
param(
  [Parameter(Mandatory=$true)][string]$Project,
  [Parameter(Mandatory=$true)][string]$Csv
)
$ErrorActionPreference = "Stop"
[xml]$xml = Get-Content -LiteralPath $Project -Encoding UTF8
$table = Import-Csv -LiteralPath $Csv -Encoding UTF8
foreach ($bp in $table) {
  $river = $xml.SelectSingleNode("floodSim/conditions/diffusionalRivers/diffusionalRiver [@name='$($bp.'河川')']")
  if ($null -eq $river) { throw "river $($bp.'河川') not found in $Project" }
  $attributes = @{
    name               = $bp.Name
    distance           = $bp."追加距離(m)"
    length             = "2 0 $([double]$bp."破堤幅" * 0.5) 900 $($bp."破堤幅")"
    isConfluenceZone   = if ($bp."合流点付近" -eq "TRUE") { "True" } else { "False" }
    wlev               = $bp."破堤開始水位(TPm)"
    leveeGlev          = "1 0 $($bp.'破堤敷高(TPm)')"
    direction          = if ($bp."左右岸" -eq "右岸") { "True" } else { "False" }
    planeGlev          = ""
    notOneway          = "True"
    reverseBreach      = "False"
    dischargeCoefAlpha = "1"
    dischargeCoefTheta = ""
    valid              = "True"
  }
  $xRiverBreaches = $river.SelectSingleNode("riverBreaches")
  if ($null -eq $xRiverBreaches) {
    $xRiverBreaches = $xml.CreateElement("riverBreaches")
    [void]$river.AppendChild($xRiverBreaches)
  }
  $xRiverBreach = $xRiverBreaches.SelectSingleNode("riverBreach [@name='$($bp.Name)']")
  if ($null -eq $xRiverBreach) {
    $xRiverBreach = $xml.CreateElement("riverBreach")
    [void]$xRiverBreaches.AppendChild($xRiverBreach)
  }
  foreach ($key in $attributes.Keys) {
    $xRiverBreach.SetAttribute($key, $attributes[$key])
  }
}
$dir = Split-Path -Parent $Project
$base = [System.IO.Path]::GetFileNameWithoutExtension($Project)
$out = Join-Path $dir ("$base" + "_scenario_S01_dam_breach_instant_full_pool.fsxproj")
$xml.Save($out)
Write-Host "Wrote $out"
