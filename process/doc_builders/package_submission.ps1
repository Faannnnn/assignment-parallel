$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$rootDir = Resolve-Path (Join-Path $scriptDir "..\..")
$configPath = Join-Path $scriptDir "config_group.json"
$submissionDir = Join-Path $rootDir "submission"

$config = Get-Content $configPath -Raw | ConvertFrom-Json
$groupNo = $config.group_no -replace '[^A-Za-z0-9_-]', ''
if ([string]::IsNullOrWhiteSpace($groupNo) -or $groupNo -eq "GroupNo") {
    $groupNo = "GroupNo"
    Write-Warning "group_no in config_group.json is still a placeholder! Update it before final ITEL upload."
}

$zipName = "${groupNo}_KK34302_Assignment2.zip"
$zipPath = Join-Path $rootDir $zipName

if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

# Clean temporary demo/compiled artifacts before zipping if desired, keeping clean source + out/
Compress-Archive -Path (Join-Path $submissionDir "*") -DestinationPath $zipPath -CompressionLevel Optimal
Write-Host "Created submission archive: $zipPath" -ForegroundColor Green
