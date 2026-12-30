# Rebuild the original, grain-only and current First Service plates in an empty trial. Never write into the masters.
[CmdletBinding()]
param(
    [string]$Source,
    [string]$Output,
    [switch]$Render,
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
)
$ErrorActionPreference = 'Stop'
if (!$Source) {
    $Source = if (Test-Path -LiteralPath "$PSScriptRoot/First Service.blend") {
        $PSScriptRoot
    } else {
        "$HOME/Desktop/Working Files/2D Art/Quarters/Historic Moments/First Service"
    }
}
$Source = (Resolve-Path -LiteralPath $Source).Path
if (!$Output) {
    $Output = "$HOME/Desktop/Codex/FirstService-$(Get-Date -Format yyyyMMdd-HHmmss-fff)"
}
if (Test-Path -LiteralPath $Output) { throw "Choose a new trial folder: $Output" }
$trial = (New-Item -ItemType Directory -Path $Output).FullName
Write-Output "Trial folder $trial"

# The approved scene.png keeps the ink conversion independent of render hardware.
$scene = "$Source/scene.png"
if ($Render) {
    & $Blender -b "$Source/First Service.blend" --factory-startup -t 3 --python-exit-code 1 --python "$Source/audit.py" -o "$trial/scene" -f 1
    if ($LASTEXITCODE) { throw 'Scene audit or render failed' }
    $scene = "$trial/scene0001.png"
}
& ffmpeg -loglevel error -i $scene -f rawvideo -pix_fmt rgb24 "$trial/scene.rgb"
if ($LASTEXITCODE) { throw 'Could not decode the data render' }

# Compare grain and colour separately on the same render.
foreach ($finish in 'Original','Grit','Approved') {
    $folder = (New-Item -ItemType Directory -Path "$trial/$finish").FullName
    Copy-Item -LiteralPath "$trial/scene.rgb" -Destination $folder
    Push-Location -LiteralPath $folder
    try {
        $inkArgs = @()
        $packArgs = @("$Source/HistoricMomentCheatTemplate.psd", '1')
        if ($finish -ne 'Approved') {
            $strength = if ($finish -eq 'Original') { '0' } else { '0.906' }
            $inkArgs = @($strength, '--legacy')
            $packArgs += '--legacy'
        }
        & node "$Source/ink.cjs" @inkArgs
        if ($LASTEXITCODE) { throw "Ink conversion failed for $finish" }
        & node "$Source/pack.cjs" @packArgs
        if ($LASTEXITCODE) { throw "PSD and DDS conversion failed for $finish" }
        & ffmpeg -loglevel error -i Moment_CSC_FirstService.dds FirstService.png
        if ($LASTEXITCODE) { throw "Texture decoding failed for $finish" }
    } finally { Pop-Location }
}

# Measure raw artwork, not the proofs composited on parchment.
foreach ($finish in 'Grit','Approved') {
    Push-Location -LiteralPath "$trial/$finish"
    try {
        New-Item -ItemType Directory -Path Grain | Out-Null
        Copy-Item -LiteralPath "$trial/Original/FirstService.rgba" -Destination Grain/Before.rgba
        Copy-Item -LiteralPath "$Source/Grain/Stock.rgba" -Destination Grain
        Write-Output "$finish compared with Original"
        & node "$Source/measure.cjs"
        if ($LASTEXITCODE) { throw 'Contrast measurement failed' }
    } finally { Pop-Location }
}

# Known SHA-256 values of the original and approved game textures.
$checks = @{
    'Original/Moment_CSC_FirstService.dds' = '155AEC028866FBAC712C65C939EA2B90AAABBD78718BB16C2E7BFC40C929D34D'
    'Approved/Moment_CSC_FirstService.dds' = '33316D90E9990261808AF65987C8DD5171B5CFC798D88DCA58371F926B20835B'
    'Grit/Moment_CSC_FirstService.dds' = '7EF45851F33B0E6B7927A844F062727C863114384D6590BF63183E9BFD6D4B69'
    'Approved/First Service.psd' = (Get-FileHash -LiteralPath "$Source/First Service.psd").Hash
    'Original/FirstService.rgba' = (Get-FileHash -LiteralPath "$Source/Grain/Before.rgba").Hash
    'Approved/FirstService.rgba' = (Get-FileHash -LiteralPath "$Source/FirstService.rgba").Hash
}
foreach ($file in $checks.Keys) {
    if ((Get-FileHash -LiteralPath "$trial/$file").Hash -ne $checks[$file]) {
        throw "$file differs from the reference. Check the saved render, any manual edits and the Blender version."
    }
}
Write-Output 'Verified all three DDS files, both RGBA buffers and the approved layered PSD.'
