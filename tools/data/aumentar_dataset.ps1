param(
    [string]$Source = (Join-Path $PSScriptRoot "../../data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip"),
    [string]$Output = (Join-Path $PSScriptRoot "../../data/roboflow/exports/v3-local/StepSafe_v3_aumentado.yolov11.zip")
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

public static class StepSafePhotoAugmenter {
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
            var encoder = ImageCodecInfo.GetImageEncoders();
            ImageCodecInfo jpeg = null;
            foreach (var item in encoder) if (item.MimeType == "image/jpeg") jpeg = item;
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
$augmented = 0
$trainImages = 0
try {
    $imageEntries = @($inputZip.Entries | Where-Object { $_.FullName -match '^train/images/[^/]+\.(jpg|jpeg)$' })
    foreach ($entry in $inputZip.Entries) {
        if ($entry.FullName.EndsWith('/')) { continue }
        $dest = $outputZip.CreateEntry($entry.FullName, [System.IO.Compression.CompressionLevel]::Optimal)
        $srcStream = $entry.Open()
        $dstStream = $dest.Open()
        try { $srcStream.CopyTo($dstStream) } finally { $dstStream.Dispose(); $srcStream.Dispose() }

        if ($entry.FullName -match '^train/images/([^/]+)\.(jpg|jpeg)$') {
            $trainImages++
            $name = $Matches[1]
            $imageStream = $entry.Open()
            $memory = [System.IO.MemoryStream]::new()
            try { $imageStream.CopyTo($memory); $bytes = $memory.ToArray() } finally { $memory.Dispose(); $imageStream.Dispose() }
            $hashBytes = [System.Security.Cryptography.SHA256]::HashData([System.Text.Encoding]::UTF8.GetBytes($name))
            $offsetValue = if (($hashBytes[0] -band 1) -eq 0) { 12.0 } else { -12.0 }
            $contrastValue = if (($hashBytes[1] -band 1) -eq 0) { 1.08 } else { 0.94 }
            $augmentedBytes = [StepSafePhotoAugmenter]::Adjust($bytes, [float]$offsetValue, [float]$contrastValue)
            $augImage = $outputZip.CreateEntry("train/images/${name}_aug_color.jpg", [System.IO.Compression.CompressionLevel]::Optimal)
            $augStream = $augImage.Open()
            try { $augStream.Write($augmentedBytes, 0, $augmentedBytes.Length) } finally { $augStream.Dispose() }

            $labelEntry = $inputZip.GetEntry("train/labels/${name}.txt")
            if ($null -eq $labelEntry) { throw "Falta etiqueta para ${name}" }
            $labelInput = $labelEntry.Open()
            $labelMemory = [System.IO.MemoryStream]::new()
            try { $labelInput.CopyTo($labelMemory); $labelBytes = $labelMemory.ToArray() } finally { $labelMemory.Dispose(); $labelInput.Dispose() }
            $augLabel = $outputZip.CreateEntry("train/labels/${name}_aug_color.txt", [System.IO.Compression.CompressionLevel]::Optimal)
            $labelOutput = $augLabel.Open()
            try { $labelOutput.Write($labelBytes, 0, $labelBytes.Length) } finally { $labelOutput.Dispose() }
            $augmented++
        }
    }

    $readme = @"
Ampliación de entrenamiento StepSafe

Se conserva el conjunto base y se añade una variante fotométrica por cada imagen de train.
Las variantes usan una modificación moderada y determinista de brillo y contraste; las cajas YOLO se copian sin cambios porque no se altera la geometría.
Validación y test permanecen intactos. Las imágenes originales y sus etiquetas también permanecen intactas.
Train: $trainImages imágenes originales + $augmented variantes = $($trainImages + $augmented).
Las transformaciones aleatorias de Ultralytics durante el entrenamiento siguen activas.
"@
    $readmeEntry = $outputZip.CreateEntry("AUMENTACION.txt")
    $readmeStream = $readmeEntry.Open()
    $readmeBytes = [System.Text.Encoding]::UTF8.GetBytes($readme)
    try { $readmeStream.Write($readmeBytes, 0, $readmeBytes.Length) } finally { $readmeStream.Dispose() }
}
finally {
    $outputZip.Dispose()
    $outputStream.Dispose()
    $inputZip.Dispose()
}

if ($trainImages -ne 128 -or $augmented -ne $trainImages) { throw "Recuento inesperado: $trainImages train, $augmented variantes" }
Write-Output "ZIP creado: $Output"
Write-Output "Train: $trainImages originales + $augmented variantes; valid y test sin cambios."
