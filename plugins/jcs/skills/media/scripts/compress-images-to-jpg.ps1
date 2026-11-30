[CmdletBinding()]
param(
    [string]$InputDirectory = '.',
    [string]$OutputDirectory = '',

    [ValidateRange(320, 3840)]
    [int]$MaxWidth = 1280,

    [ValidateRange(20, 5000)]
    [int]$TargetKilobytes = 200,

    [ValidateRange(2, 20)]
    [int]$StartQuality = 4,

    [ValidateRange(320, 1920)]
    [int]$MinWidth = 640,

    [switch]$Overwrite
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ffmpeg) {
    throw 'ffmpeg was not found in PATH.'
}
if ($MinWidth -gt $MaxWidth) {
    throw 'MinWidth cannot be greater than MaxWidth.'
}

$inputPath = (Resolve-Path -LiteralPath $InputDirectory).Path
if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $outputPath = Join-Path $inputPath 'jpg'
}
else {
    $outputPath = [System.IO.Path]::GetFullPath($OutputDirectory)
}
New-Item -ItemType Directory -Path $outputPath -Force | Out-Null

$images = Get-ChildItem -LiteralPath $inputPath -File -Filter '*.png' |
    Where-Object { $_.Name -notlike '_*' } |
    Sort-Object Name

if (-not $images) {
    throw "No PNG images were found in: $inputPath"
}

$targetBytes = $TargetKilobytes * 1KB
$results = foreach ($image in $images) {
    $destination = Join-Path $outputPath ($image.BaseName + '.jpg')

    if ((Test-Path -LiteralPath $destination) -and -not $Overwrite) {
        Write-Warning "Skipping existing file: $destination (use -Overwrite to replace it)"
        continue
    }

    $temporary = Join-Path $outputPath ('.tmp-{0}-{1}.jpg' -f $image.BaseName, [guid]::NewGuid().ToString('N'))
    $attemptWidth = $MaxWidth
    $quality = $StartQuality
    $complete = $false

    try {
        while (-not $complete) {
            $videoFilter = "scale=w='min($attemptWidth,iw)':h=-2:flags=lanczos,format=yuvj420p"
            $arguments = @(
                '-hide_banner', '-loglevel', 'error', '-y',
                '-i', $image.FullName,
                '-vf', $videoFilter,
                '-frames:v', '1',
                '-q:v', $quality.ToString(),
                '-map_metadata', '-1',
                $temporary
            )

            & $ffmpeg.Source @arguments
            if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $temporary)) {
                throw "ffmpeg failed while processing: $($image.FullName)"
            }

            $outputBytes = (Get-Item -LiteralPath $temporary).Length
            if ($outputBytes -le $targetBytes) {
                $complete = $true
            }
            elseif ($quality -lt 18) {
                $quality += 2
            }
            elseif ($attemptWidth -gt $MinWidth) {
                $attemptWidth = [Math]::Max($MinWidth, [int]($attemptWidth * 0.85))
                $quality = [Math]::Min($StartQuality + 2, 18)
            }
            else {
                Write-Warning "$($image.Name) could not reach $TargetKilobytes KB without shrinking below ${MinWidth}px."
                $complete = $true
            }
        }

        Move-Item -LiteralPath $temporary -Destination $destination -Force
        $finalBytes = (Get-Item -LiteralPath $destination).Length
        $inputBytes = $image.Length

        [PSCustomObject]@{
            Source           = $image.Name
            Output           = [System.IO.Path]::GetFileName($destination)
            WidthLimit       = $attemptWidth
            JpegQuality      = $quality
            InputSizeKB      = [Math]::Round($inputBytes / 1KB, 1)
            OutputSizeKB     = [Math]::Round($finalBytes / 1KB, 1)
            ReductionPercent = [Math]::Round((1 - ($finalBytes / [double]$inputBytes)) * 100, 1)
            UnderTarget      = $finalBytes -le $targetBytes
        }
    }
    finally {
        if (Test-Path -LiteralPath $temporary) {
            Remove-Item -LiteralPath $temporary -Force
        }
    }
}

$results | Format-Table -AutoSize
