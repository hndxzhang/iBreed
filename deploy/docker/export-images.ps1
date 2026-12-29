# Export the three images as one tar for the Linux server.
#
#   powershell -ExecutionPolicy Bypass -File deploy\docker\export-images.ps1
#
# Writes ibreed-v0.1-images.tar beside this folder's parent (the project root),
# or to -Out if given. The tar is what travels to the server: `docker load -i`
# there reconstructs all three images without compiling anything.

param(
    [string]$Out = "",
    [string]$Tag = "0.1.0"
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path (Join-Path $here '..\..')
if (-not $Out) { $Out = Join-Path $root 'ibreed-v0.1-images.tar' }

$images = @(
    "igs-platform-runtime:4.6.2",
    "igs-platform-api:$Tag",
    "igs-platform-web:$Tag"
)

foreach ($image in $images) {
    $found = docker image inspect $image 2>$null
    if (-not $found) {
        throw "Missing image $image — run the build first."
    }
    $size = docker image inspect $image --format '{{.Size}}'
    Write-Host ("{0,-32} {1,8:N0} MB" -f $image, ([double]$size / 1MB))
}

Write-Host ""
Write-Host "Exporting to $Out ..."
docker save -o $Out @images
if ($LASTEXITCODE -ne 0) { throw "docker save failed" }

$tar = Get-Item $Out
Write-Host ("Done: {0:N0} MB" -f ($tar.Length / 1MB))
Write-Host ""
Write-Host "On the server:"
Write-Host "  docker load -i $($tar.Name)"
