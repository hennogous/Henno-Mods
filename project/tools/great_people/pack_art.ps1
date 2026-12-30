# Build the review textures outside the project. Inputs are the six approved
# showcase PNGs and three GreatWorks PNG atlases in png/, and square portrait
# cutouts in portraits/. Only the pioneers allow missing portrait inputs.
# Use PowerShell 7 on Windows.
param(
    [Parameter(Mandatory)][string]$ArtRoot,
    [string]$Texconv = (Join-Path $PSScriptRoot '../directxtex/texconv.exe')
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$png = Join-Path $ArtRoot 'png'
$dds = Join-Path $ArtRoot 'dds'
$portraits = Join-Path $ArtRoot 'portraits'
New-Item -ItemType Directory -Force -Path $dds | Out-Null

# Row-major order matches ModSupport_RGP.sql. Preserve the generated alpha
# rather than imposing a circular mask. A narrow gutter protects atlas edges.
$ids = @(
    'LYDIA', 'JIANZHEN', 'WANG_ZHEN',
    'HARRY_BAILLY', 'KILIC_ALI', 'CATERINA_SFORZA',
    'LI_SHIZHEN', 'ARCIMBOLDO', 'SHARAKU',
    'FRANCESCO_DATINI', 'YAEZAKIYA_GENROKU', 'OLIVER_EVANS'
)
# Use the existing district emblem (cell 0) only for pending pioneer art.
# A reviewed square master takes precedence without changing the icon index.
$emblems = @{FRANCESCO_DATINI='TAILORS'; YAEZAKIYA_GENROKU='APOTHECARIES'; OLIVER_EVANS='BAKERS'}
$textures = Join-Path $PSScriptRoot '../../../Civ Supply Chains/Textures'
$atlas = [Drawing.Bitmap]::new(480, 640)
$g = [Drawing.Graphics]::FromImage($atlas)
try {
    $g.InterpolationMode = 'HighQualityBicubic'
    $g.PixelOffsetMode = 'HighQuality'
    for ($i = 0; $i -lt $ids.Count; $i++) {
        $id = $ids[$i]
        $file = Join-Path $portraits "$id.png"
        $emblem = $emblems.ContainsKey($id) -and !(Test-Path -LiteralPath $file)
        if ($emblem) {
            $stem = 'CSC_' + $emblems[$id] + '_256'
            & $Texconv -nologo -y -ft png --ignore-srgb -o $png (Join-Path $textures "$stem.dds")
            if ($LASTEXITCODE -ne 0) { throw "Cannot decode $stem" }
            $file = Join-Path $png "$stem.png"
        }
        $source = [Drawing.Image]::FromFile($file)
        try {
            if ($source.Width -ne $source.Height) { throw "Non-square portrait $id" }
            $x = ($i % 3) * 160 + 2
            $y = [int][Math]::Floor($i / 3) * 160 + 2
            if ($emblem) {
                if ($source.Width -ne 1024) { throw "Unexpected district atlas $stem" }
                $g.DrawImage($source,[Drawing.Rectangle]::new($x,$y,156,156),0,0,256,256,[Drawing.GraphicsUnit]::Pixel)
            } else {
                $g.DrawImage($source, $x, $y, 156, 156)
            }
        } finally {
            $source.Dispose()
        }
    }
    $atlas.Save((Join-Path $png 'CSC_RGP160.png'), [Drawing.Imaging.ImageFormat]::Png)
} finally {
    $g.Dispose()
    $atlas.Dispose()
}

# These UI pixels already contain display-ready RGB. Without --ignore-srgb
# texconv linearizes tagged PNGs when targeting plain BGRA, darkening the UI.
$stems = @(
    'CSC_RGP160', 'CSC_GreatWorks45', 'CSC_GreatWorks64', 'CSC_GreatWorks256',
    'CSC_ARCIMBOLDO_1', 'CSC_ARCIMBOLDO_2', 'CSC_ARCIMBOLDO_3',
    'CSC_SHARAKU_1', 'CSC_SHARAKU_2', 'CSC_SHARAKU_3'
)
$inputs = foreach ($stem in $stems) { Join-Path $png "$stem.png" }
& $Texconv -nologo -y -m 1 --ignore-srgb -f B8G8R8A8_UNORM -o $dds @inputs
if ($LASTEXITCODE -ne 0) { throw 'Great People texture conversion failed' }

# Compare every channel to the PNG, including antialiased edge alpha.
# This uncompressed legacy DDS layout has one 128-byte header then BGRA.
foreach ($stem in $stems) {
    $file = [IO.File]::ReadAllBytes((Join-Path $dds "$stem.dds"))
    $image = [Drawing.Bitmap]::new((Join-Path $png "$stem.png"))
    try {
        $rect = [Drawing.Rectangle]::new(0, 0, $image.Width, $image.Height)
        $bits = $image.LockBits($rect, 'ReadOnly', 'Format32bppArgb')
        try {
            $bgra = [byte[]]::new($bits.Stride * $image.Height)
            [Runtime.InteropServices.Marshal]::Copy($bits.Scan0, $bgra, 0, $bgra.Length)
            if ($file.Length -ne 128 + $bgra.Length -or
                [BitConverter]::ToUInt32($file, 12) -ne $image.Height -or
                [BitConverter]::ToUInt32($file, 16) -ne $image.Width -or
                [BitConverter]::ToUInt32($file, 92) -ne 0x00ff0000 -or
                -not [Linq.Enumerable]::SequenceEqual[byte]($bgra, [Linq.Enumerable]::Skip[byte]($file, 128))) {
                throw "DDS does not match the display-ready PNG for $stem"
            }
        } finally {
            $image.UnlockBits($bits)
        }
    } finally {
        $image.Dispose()
    }
}
Write-Output 'All ten DDS files match the source PNG pixels.'
