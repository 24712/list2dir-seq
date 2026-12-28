param(
    [Parameter(Mandatory = $true)]
    [string]$ListFile,

    [string]$DestDir
)

$cleanList = $ListFile.Trim().Trim('"').Trim("'")
if (-not (Test-Path -LiteralPath $cleanList -PathType Leaf)) {
    Write-Error "List file not found: $cleanList"
    exit 1
}

$resolvedList = (Resolve-Path -LiteralPath $cleanList).Path
$listDir = Split-Path -LiteralPath $resolvedList -Parent
$listBaseName = [System.IO.Path]::GetFileNameWithoutExtension($resolvedList)

if ([string]::IsNullOrWhiteSpace($DestDir)) {
    $cleanDest = Join-Path -Path $listDir -ChildPath $listBaseName
} else {
    $cleanDest = $DestDir.Trim().Trim('"').Trim("'")
}

New-Item -ItemType Directory -Path $cleanDest -Force | Out-Null
$logPath = Join-Path -Path $cleanDest -ChildPath "copy_report.tsv"
"Status`tSeq`tSourcePath`tOutputName`tReason" | Set-Content -LiteralPath $logPath -Encoding UTF8

$rawLines = Get-Content -LiteralPath $resolvedList -Encoding UTF8
$entries = @($rawLines | ForEach-Object { $_.Trim().Trim('"').Trim("'") } | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })

if ($entries.Count -eq 0) {
    Write-Warning "List file has no non-empty lines."
    exit 0
}

$seq = 1
$ok = 0
$missing = 0

foreach ($item in $entries) {
    if ([string]::IsNullOrWhiteSpace($item)) { continue }

    if (-not (Test-Path -LiteralPath $item -PathType Leaf)) {
        $missing++
        Write-Host "[MISSING] $item" -ForegroundColor Red
        "MISSING`t-`t$item`t-`tNot found on disk" | Add-Content -LiteralPath $logPath -Encoding UTF8
        continue
    }

    $srcFull = (Resolve-Path -LiteralPath $item).Path
    $origName = [System.IO.Path]::GetFileName($srcFull)
    $prefix = "{0:D3}" -f $seq
    $outName = "${prefix}_${origName}"
    $outFull = Join-Path -Path $cleanDest -ChildPath $outName

    try {
        Copy-Item -LiteralPath $srcFull -Destination $outFull -Force -ErrorAction Stop
        $ok++
        Write-Host "[OK $prefix] $origName" -ForegroundColor Green
        "OK`t$prefix`t$srcFull`t$outName`tCopied" | Add-Content -LiteralPath $logPath -Encoding UTF8
        $seq++
    }
    catch {
        $missing++
        Write-Host "[ERROR] $srcFull -> $($_.Exception.Message)" -ForegroundColor Red
        "ERROR`t$prefix`t$srcFull`t$outName`t$($_.Exception.Message)" | Add-Content -LiteralPath $logPath -Encoding UTF8
    }
}

Write-Host "`nDone -> Copied: $ok | Missing/Errors: $missing | Total entries: $($entries.Count)" -ForegroundColor Cyan
Write-Host "Report saved to: $logPath" -ForegroundColor Yellow

