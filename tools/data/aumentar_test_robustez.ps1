param(
    [string]$Source = (Join-Path $PSScriptRoot "../../data/roboflow/exports/v3-local/StepSafe_v3_aumentado.yolov11.zip"),
    [string]$Output = (Join-Path $PSScriptRoot "../../data/roboflow/exports/v4-local/StepSafe_v4_test_aumentado.yolov11.zip")
)

$ErrorActionPreference = "Stop"
$Source = [System.IO.Path]::GetFullPath($Source)
$Output = [System.IO.Path]::GetFullPath($Output)
if (-not (Test-Path -LiteralPath $Source -PathType Leaf)) { throw "No existe el ZIP de entrada: $Source" }
if (Test-Path -LiteralPath $Output) { throw "Ya existe el resultado; no se sobrescribe: $Output" }
New-Item -ItemType Directory -Path (Split-Path -Parent $Output) -Force | Out-Null

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -TypeDefinition @'
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;

public static class StepSafeTestAugmenter {
    public static byte[] Adjust(byte[] input, float brightness, float contrast) {
        using (var source = Image.FromStream(new MemoryStream(input)))
        using (var bitmap = new Bitmap(source.Width, source.Height, PixelFormat.Format24bppRgb))
        using (var graphics = Graphics.FromImage(bitmap))
        using (var attributes = new ImageAttributes())
        using (var output = new MemoryStream()) {
            float offset = brightness / 255f;
            var matrix = new ColorMatrix(new float[][] {
                new float[] {contrast, 0, 0, 0, 0},
                new float[] {0, contrast, 0, 0, 0},
                new float[] {0, 0, contrast, 0, 0},
                new float[] {0, 0, 0, 1, 0},
                new float[] {offset, offset, offset, 0, 1}
            });
            attributes.SetColorMatrix(matrix);
            graphics.DrawImage(source, new Rectangle(0, 0, bitmap.Width, bitmap.Height),
                0, 0, source.Width, source.Height, GraphicsUnit.Pixel, attributes);
            ImageCodecInfo jpeg = null;
            foreach (var item in ImageCodecInfo.GetImageEncoders()) if (item.MimeType == "image/jpeg") jpeg = item;
            var parameters = new EncoderParameters(1);
            parameters.Param[0] = new EncoderParameter(Encoder.Quality, 94L);
            bitmap.Save(output, jpeg, parameters);
            return output.ToArray();
        }
    }
}
'@ -ReferencedAssemblies @([System.Drawing.Image].Assembly.Location, [System.Reflection.Assembly]::Load('System.Private.Windows.GdiPlus').Location, [System.Reflection.Assembly]::Load('System.Private.Windows.Core').Location, [System.Drawing.Rectangle].Assembly.Location)

$inputZip = [System.IO.Compression.ZipFile]::OpenRead($Source)
$outputStream = [System.IO.File]::Open($Output, [System.IO.FileMode]::CreateNew)
$outputZip = [System.IO.Compression.ZipArchive]::new($outputStream, [System.IO.Compression.ZipArchiveMode]::Create)
$originals = 0
$variants = 0
try {
    $imageEntries = @($inputZip.Entries | Where-Object { $_.FullName -match '^test/images/[^/]+\.(jpg|jpeg)$' })
    foreach ($entry in $inputZip.Entries) {
        if ($entry.FullName.EndsWith('/')) { continue }
        $dest = $outputZip.CreateEntry($entry.FullName, [System.IO.Compression.CompressionLevel]::Optimal)
        $srcStream = $entry.Open()
        $dstStream = $dest.Open()
        try { $srcStream.CopyTo($dstStream) } finally { $dstStream.Dispose(); $srcStream.Dispose() }

        if ($entry.FullName -match '^test/images/([^/]+)\.(jpg|jpeg)$') {
            $originals++
            $name = $Matches[1]
            $ext = $Matches[2].ToLowerInvariant()
            $imageStream = $entry.Open()
            $memory = [System.IO.MemoryStream]::new()
            try { $imageStream.CopyTo($memory); $bytes = $memory.ToArray() } finally { $memory.Dispose(); $imageStream.Dispose() }

            $labelEntry = $inputZip.GetEntry("test/labels/${name}.txt")
            if ($null -eq $labelEntry) { throw "Falta etiqueta para ${name}" }
            $labelInput = $labelEntry.Open()
            $labelMemory = [System.IO.MemoryStream]::new()
            try { $labelInput.CopyTo($labelMemory); $labelBytes = $labelMemory.ToArray() } finally { $labelMemory.Dispose(); $labelInput.Dispose() }

            foreach ($variant in @(
                @{ suffix = 'bright'; brightness = 15.0; contrast = 1.08 },
                @{ suffix = 'dim'; brightness = -15.0; contrast = 0.94 }
            )) {
                $stem = "${name}_aug_$($variant.suffix)"
                $augmentedBytes = [StepSafeTestAugmenter]::Adjust($bytes, [float]$variant.brightness, [float]$variant.contrast)
                $augImage = $outputZip.CreateEntry("test_augmented/images/${stem}.${ext}", [System.IO.Compression.CompressionLevel]::Optimal)
                $augStream = $augImage.Open()
                try { $augStream.Write($augmentedBytes, 0, $augmentedBytes.Length) } finally { $augStream.Dispose() }
                $augLabel = $outputZip.CreateEntry("test_augmented/labels/${stem}.txt", [System.IO.Compression.CompressionLevel]::Optimal)
                $labelOutput = $augLabel.Open()
                try { $labelOutput.Write($labelBytes, 0, $labelBytes.Length) } finally { $labelOutput.Dispose() }
                $variants++
            }
        }
    }

    $augYaml = @'
path: .
train: train/images
val: valid/images
test: test_augmented/images
nc: 3
names: ['papelera', 'poste', 'senal']
'@
    $yamlEntry = $outputZip.CreateEntry("data_test_augmented.yaml")
    $yamlStream = $yamlEntry.Open()
    $yamlBytes = [System.Text.Encoding]::UTF8.GetBytes($augYaml)
    try { $yamlStream.Write($yamlBytes, 0, $yamlBytes.Length) } finally { $yamlStream.Dispose() }

    $note = @"
Test de robustez sintético derivado de v3.
Contiene dos variantes fotométricas por foto original de test: brillo/contraste más alto y más bajo.
Las cajas se copian porque no se altera la geometría.
El test original (23 fotos) permanece intacto en test/ y el test aumentado (46 variantes) está separado en test_augmented/.
Evalúa e informa ambos conjuntos por separado: las variantes heredan las escenas originales y no son 46 escenas independientes.
"@
    $noteEntry = $outputZip.CreateEntry("TEST_AUMENTADO_LEEME.txt")
    $noteStream = $noteEntry.Open()
    $noteBytes = [System.Text.Encoding]::UTF8.GetBytes($note)
    try { $noteStream.Write($noteBytes, 0, $noteBytes.Length) } finally { $noteStream.Dispose() }
}
finally {
    $outputZip.Dispose()
    $outputStream.Dispose()
    $inputZip.Dispose()
}

if ($originals -ne 23 -or $variants -ne 46) { throw "Recuento inesperado: $originals originales y $variants variantes" }
Write-Output "ZIP creado: $Output"
Write-Output "Test original: $originals; test de robustez sintético: $variants. Se evalúan por separado."
