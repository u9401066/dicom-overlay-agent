param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path,
    [string]$OpenClawRoot = "",
    [string]$PluginSource = ""
)

$ErrorActionPreference = "Stop"
$providerName = "@openclaw/codex"
$providerVersion = "2026.7.1-1"
$providerDependencies = @("typebox", "ws", "zod")

function Remove-TreeWithRetry {
    # Antivirus, search indexing and editor watchers briefly hold handles on
    # freshly installed packages. Retry those locks; still fail if they persist.
    param([Parameter(Mandatory)][string]$Path, [int]$MaxAttempts = 6)

    for ($attempt = 1; $attempt -le $MaxAttempts; $attempt++) {
        try {
            Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction Stop
            return
        } catch {
            if (-not (Test-Path -LiteralPath $Path)) {
                return
            }
            if ($attempt -eq $MaxAttempts) {
                throw
            }
            Start-Sleep -Milliseconds (250 * [Math]::Pow(2, $attempt - 1))
        }
    }
}

function Test-StagedProviderComplete {
    # migration-bundle.json is written last, so it only marks a finished copy.
    # Check the payload too: a marker alone must never make a bundle trusted.
    param([Parameter(Mandatory)][string]$Path)

    $required = @(
        "migration-bundle.json", "package.json", "openclaw.plugin.json", "dist\index.js"
    )
    $required += @($providerDependencies | ForEach-Object { "node_modules\$_\package.json" })
    foreach ($relative in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $Path $relative) -PathType Leaf)) {
            return $false
        }
    }
    $marker = Get-Content -LiteralPath (Join-Path $Path "migration-bundle.json") -Raw |
        ConvertFrom-Json
    $staged = Get-Content -LiteralPath (Join-Path $Path "package.json") -Raw |
        ConvertFrom-Json
    return (
        $marker.package -eq $providerName -and
        $marker.version -eq $providerVersion -and
        $staged.name -eq $providerName -and
        $staged.version -eq $providerVersion
    )
}

$repo = Resolve-Path $RepoRoot
if (-not $OpenClawRoot) {
    $OpenClawRoot = Join-Path $repo "openclaw\node_modules\openclaw"
}
if (-not $PluginSource) {
    $PluginSource = Join-Path $repo "openclaw\node_modules\@openclaw\codex"
}
$openclaw = Resolve-Path $OpenClawRoot
$destination = Join-Path $openclaw "dist\extensions\codex"
$sourceAvailable = Test-Path $PluginSource
$sourceEntry = Join-Path $PluginSource "dist\index.js"
# Pruning removes the source entry point first (see below). A source without it
# next to a complete staged copy is therefore an interrupted prune: keep the
# copy and resume pruning instead of failing on every later run.
$resumePrune = $sourceAvailable -and
    -not (Test-Path -LiteralPath $sourceEntry) -and
    (Test-StagedProviderComplete -Path $destination)
if ($resumePrune) {
    Write-Host "[INFO] Resuming an interrupted Codex runtime prune; staged provider is intact."
} elseif ($sourceAvailable) {
    $source = Resolve-Path $PluginSource
    $package = Get-Content (Join-Path $source "package.json") -Raw | ConvertFrom-Json
    if ($package.name -ne $providerName -or $package.version -ne $providerVersion) {
        throw "Unexpected Codex migration provider identity/version."
    }
    if (-not (Test-Path (Join-Path $source "dist\index.js"))) {
        throw "Codex migration provider dist/index.js is missing."
    }

    if (Test-Path $destination) {
        $resolvedDestination = Resolve-Path $destination
        if (-not $resolvedDestination.Path.StartsWith($openclaw.Path)) {
            throw "Refusing to replace migration provider outside OpenClaw runtime."
        }
        Remove-TreeWithRetry -Path $resolvedDestination.Path
    }
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    Copy-Item -LiteralPath (Join-Path $source "dist") -Destination $destination -Recurse
    Copy-Item -LiteralPath (Join-Path $source "package.json") -Destination $destination
    Copy-Item -LiteralPath (Join-Path $source "openclaw.plugin.json") -Destination $destination
    New-Item -ItemType Directory -Force -Path (Join-Path $destination "node_modules") | Out-Null
    foreach ($dependency in $providerDependencies) {
        $dependencySource = Join-Path $source "node_modules\$dependency"
        if (-not (Test-Path $dependencySource)) {
            throw "Codex migration dependency is missing: $dependency"
        }
        Copy-Item -LiteralPath $dependencySource `
            -Destination (Join-Path $destination "node_modules") -Recurse
    }

    $metadata = [ordered]@{
        schema_version = 1
        package = $providerName
        version = $providerVersion
        purpose = "oauth_migration_only"
        codex_agent_runtime_dependencies_bundled = $false
        omitted_dependencies = @("@openai/codex", "@openai/codex-*-*")
    }
    $metadata | ConvertTo-Json -Depth 4 |
        Set-Content -LiteralPath (Join-Path $destination "migration-bundle.json") -Encoding utf8
} elseif (-not (Test-StagedProviderComplete -Path $destination)) {
    throw "Neither the pinned source package nor a staged migration provider exists."
}

$runtimeNodeModules = Resolve-Path (Join-Path $repo "openclaw\node_modules")
$runtimePackages = @(
    (Join-Path $runtimeNodeModules "@openclaw\codex"),
    (Join-Path $runtimeNodeModules "@openai\codex")
)
$openaiScope = Join-Path $runtimeNodeModules "@openai"
if (Test-Path $openaiScope) {
    $runtimePackages += @(
        Get-ChildItem -LiteralPath $openaiScope -Directory |
            Where-Object { $_.Name -eq "codex" -or $_.Name -like "codex-*" } |
            Select-Object -ExpandProperty FullName
    )
}
# Invalidate the source before any recursive delete so every partially pruned
# state is recognizable. If this file is locked, nothing has been removed yet.
if (Test-Path -LiteralPath $sourceEntry) {
    $resolvedEntry = Resolve-Path -LiteralPath $sourceEntry
    if ($resolvedEntry.Path.StartsWith($runtimeNodeModules.Path)) {
        Remove-TreeWithRetry -Path $resolvedEntry.Path
    }
}
foreach ($runtimePackage in $runtimePackages) {
    if (-not (Test-Path $runtimePackage)) {
        continue
    }
    $resolvedPackage = Resolve-Path $runtimePackage
    if (-not $resolvedPackage.Path.StartsWith($runtimeNodeModules.Path)) {
        throw "Refusing to prune Codex runtime outside repo-local node_modules."
    }
    Remove-TreeWithRetry -Path $resolvedPackage.Path
}

$codexBinaries = @(
    Get-ChildItem -LiteralPath $runtimeNodeModules -Recurse -File -Filter "codex.exe"
)
if ($codexBinaries.Count -gt 0) {
    throw "Codex agent runtime binaries remain after OAuth provider staging."
}

$size = Get-ChildItem -LiteralPath $destination -Recurse -File |
    Measure-Object Length -Sum
if ($size.Sum -gt 32MB) {
    throw "Codex OAuth migration bundle unexpectedly exceeds 32 MB."
}
Write-Host "[OK] Staged trusted OAuth-only Codex migration provider: $([Math]::Round($size.Sum / 1MB, 2)) MB"
Write-Host "[OK] Pruned full Codex agent runtime packages and platform binaries."
