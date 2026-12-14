Add-Type -AssemblyName System.Drawing
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$manifest=Import-Csv (Join-Path $projectRoot 'muestra_manifest.csv')
$sourceNames=@{ poste='Electrical Pole'; señal='Traffic sign'; papelera='Dustbin' }
$targets=@{ train=@{poste=20;señal=20;papelera=20}; valid=@{poste=5;señal=4;papelera=4}; test=@{poste=4;señal=4;papelera=4} }
$chosen=@{}
foreach($split in @('train','valid','test')){
  $chosen[$split]=[Collections.Generic.List[object]]::new(); $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
  foreach($class in @('poste','señal','papelera')){
    $candidates=@($manifest | Where-Object { $_.split -eq $split -and $_.clases_origen -like "*$($sourceNames[$class])*" } | Sort-Object { Get-Random })
    $added=0
    foreach($row in $candidates){
      if($seen.Add($row.imagen)) { $chosen[$split].Add($row); $added++ }
      if($added -ge $targets[$split][$class]){break}
    }
    if($added -lt $targets[$split][$class]){throw "No hay suficientes imágenes reales de $class en $split."}
  }
}
$number=0; $all=[Collections.Generic.List[object]]::new()
foreach($split in @('train','valid','test')){
  foreach($row in $chosen[$split]){
    $number++; $name=('real_{0:D3}.jpg' -f $number)
    $imgOut=Join-Path $PSScriptRoot "$split\images"; $labOut=Join-Path $PSScriptRoot "$split\labels"
    New-Item -ItemType Directory -Force $imgOut,$labOut | Out-Null
    $imageIn=Join-Path $projectRoot "$split\images\$($row.imagen)"
    $labelIn=Join-Path $projectRoot "$split\labels\$([IO.Path]::ChangeExtension($row.imagen,'.txt'))"
    Copy-Item -LiteralPath $imageIn -Destination (Join-Path $imgOut $name) -Force
    Copy-Item -LiteralPath $labelIn -Destination (Join-Path $labOut ([IO.Path]::ChangeExtension($name,'.txt'))) -Force
    $all.Add([pscustomobject]@{split=$split; imagen=$name; archivo_origen=$row.imagen; clases=$row.clases_origen; fuente='ROD-Dataset / Abtinzandi'})
  }
}
$all | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $PSScriptRoot 'manifest.csv')
# Three animated photo reels assembled from genuine source photographs.
$codec=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/gif' | Select-Object -First 1
for($v=1;$v -le 3;$v++){
  $trainRows=@($all | Where-Object split -eq 'train'); $files=[Collections.Generic.List[object]]::new()
  for($j=0;$j -lt 4;$j++){foreach($offset in @(0,20,40)){$files.Add($trainRows[$offset+(($v-1)*4)+$j])}}
  $frames=[Collections.Generic.List[Drawing.Bitmap]]::new()
  foreach($item in $files){$frames.Add([Drawing.Bitmap]::new((Join-Path $PSScriptRoot "train\images\$($item.imagen)")))}
  $ep=[Drawing.Imaging.EncoderParameters]::new(1); $ep.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::SaveFlag,[long][Drawing.Imaging.EncoderValue]::MultiFrame)
  $dest=Join-Path $PSScriptRoot ('video_fotos_reales_{0:D2}.gif' -f $v); $frames[0].Save($dest,$codec,$ep)
  $ep.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::SaveFlag,[long][Drawing.Imaging.EncoderValue]::FrameDimensionTime)
  for($f=1;$f -lt $frames.Count;$f++){$frames[0].SaveAdd($frames[$f],$ep)}
  $ep.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::SaveFlag,[long][Drawing.Imaging.EncoderValue]::Flush); $frames[0].SaveAdd($ep)
  foreach($frame in $frames){$frame.Dispose()}; $ep.Dispose()
}
@'
path: .\
train: train/images
val: valid/images
test: test/images
names:
  0: poste
  1: señal
  2: papelera
'@ | Set-Content -Encoding utf8 (Join-Path $PSScriptRoot 'data.yaml')
