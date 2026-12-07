#Requires -Version 5.1
<#[ Windows PowerShell 5.1 / PowerShell 7; reads the local Docker catalog. ]#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][ValidatePattern('^[a-z0-9][a-z0-9_-]*$')][string]$ProjectName,
    [string]$OutputDirectory,
    [string[]]$ComposeFile = @('docker-compose.yml')
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path $PSScriptRoot -Parent
$PreviousLocation = Get-Location
$Release = 'catalog-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8)
$ComposeArgs = @('compose','-p',$ProjectName)
foreach ($File in $ComposeFile) { $ComposeArgs += @('-f',$File) }
try {
    Set-Location -LiteralPath $RepoRoot
    if (-not $OutputDirectory) { $OutputDirectory = Join-Path $RepoRoot 'exports' }
    $OutputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
    [void](New-Item -ItemType Directory -Force -Path $OutputDirectory)
    $Helper = Join-Path $PSScriptRoot 'export_catalog.py'
    & docker @ComposeArgs config --quiet
    if ($LASTEXITCODE -ne 0) { throw 'Configurazione Compose non valida.' }
    $DatabaseId = @(& docker @ComposeArgs ps -q db)
    if ($LASTEXITCODE -ne 0 -or $DatabaseId.Count -ne 1 -or -not $DatabaseId[0]) {
        throw "Avvia prima il progetto corretto: docker compose -p $ProjectName up -d --wait"
    }
    & docker @ComposeArgs run --rm --no-deps -T --env PYTHONPATH=/code --volume "${OutputDirectory}:/publication" `
        --volume "${Helper}:/tmp/hhe-export-catalog.py:ro" api python /tmp/hhe-export-catalog.py `
        --destination "/publication/$Release" --release $Release
    if ($LASTEXITCODE -ne 0) { throw 'Esportazione del catalogo non riuscita; il database locale non e stato modificato.' }
    Write-Host ('Pacchetto da condividere: ' + (Join-Path $OutputDirectory ($Release + '.hhe-catalog.zip')))
    Write-Host 'Il pacchetto non viene pubblicato automaticamente e non contiene il backup personale completo.'
} finally {
    Set-Location -LiteralPath $PreviousLocation
}
