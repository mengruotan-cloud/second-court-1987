# Recreate the 307 door plate at Windows shell icon sizes.
[CmdletBinding()]param([string]$Output)
if(-not $Output){$Output=Join-Path $PSScriptRoot 'Plate307.ico'}
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$Frames = @()
$Sizes = @(16,20,24,32,40,48,64,96,128,256)
foreach($Side in $Sizes) {
    $Map = [Drawing.Bitmap]::new($Side,$Side,[Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $G = [Drawing.Graphics]::FromImage($Map)
    $Pens = [Collections.ArrayList]::new()
    function New-PlateBrush([string]$Color) {
        $B = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($Color))
        [void]$Pens.Add($B)
        return $B
    }
    function New-PlateRim([string]$Color,[float]$Width) {
        $P = [Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($Color),$Width)
        [void]$Pens.Add($P)
        return $P
    }
    function Add-Plate([int]$Left,[int]$Top,[int]$W,[int]$H,[int]$Radius,[string]$Color) {
        $Path = [Drawing.Drawing2D.GraphicsPath]::new()
        $D = 2*$Radius
        $Path.AddArc($Left,$Top,$D,$D,180,90)
        $Path.AddArc($Left+$W-$D,$Top,$D,$D,270,90)
        $Path.AddArc($Left+$W-$D,$Top+$H-$D,$D,$D,0,90)
        $Path.AddArc($Left,$Top+$H-$D,$D,$D,90,90)
        $Path.CloseFigure()
        $G.FillPath((New-PlateBrush $Color),$Path)
        $Path.Dispose()
    }
    try {
        $G.SmoothingMode='AntiAlias'
        $G.TextRenderingHint='AntiAliasGridFit'
        $G.ScaleTransform(($Side/256.0),($Side/256.0))
        Add-Plate 9 6 238 244 28 '#131c19'
        Add-Plate 14 10 228 234 24 '#937353'
        Add-Plate 18 15 220 225 21 '#152a28'
        $G.FillRectangle((New-PlateBrush '#25423b'),28,32,200,193)
        $G.FillRectangle((New-PlateBrush '#0e1b19'),40,39,176,181)
        $G.FillRectangle((New-PlateBrush '#e5ae5f'),202,40,6,180)
        $G.FillRectangle((New-PlateBrush '#913b27'),43,40,158,181)
        $G.FillRectangle((New-PlateBrush '#461d18'),51,48,144,171)
        $G.FillRectangle((New-PlateBrush '#602c20'),63,56,118,163)
        if($Side -ge 48){
            foreach($X in @(68,80,91,125,154,164,173)) {
                $G.DrawLine((New-PlateRim '#48241b' 1.4),$X,60,$X,219)
            }
            $G.FillEllipse((New-PlateBrush '#2a1510'),107,171,33,33)
            $G.FillEllipse((New-PlateBrush '#bc874f'),109,171,29,29)
            $G.FillEllipse((New-PlateBrush '#10211e'),113,175,21,21)
            $G.FillEllipse((New-PlateBrush '#fde1a5'),117,178,7,6)
            $G.DrawLine((New-PlateRim '#fdce7f' 3),201,219,113,233)
        }
        Add-Plate 3 65 250 105 17 '#151b18'
        Add-Plate 4 60 248 104 16 '#c49764'
        Add-Plate 7 61 242 98 14 '#efe2b9'
        Add-Plate 12 66 232 88 11 '#103c35'
        if($Side -ge 48) {
            foreach($X in @(22,234)) {
                $G.FillEllipse((New-PlateBrush '#071c18'),($X-5),109,11,11)
                $G.FillEllipse((New-PlateBrush '#c3a579'),($X-5),107,10,10)
                $G.DrawLine((New-PlateRim '#604b35' 1.8),($X-3),114,($X+3),110)
            }
        }
        $Ink=New-PlateBrush '#fff1c9'
        $Face=[Drawing.Font]::new('Arial',99,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
        $Format=[Drawing.StringFormat]::GenericTypographic.Clone()
        $Format.Alignment=[Drawing.StringAlignment]::Center
        $Format.LineAlignment=[Drawing.StringAlignment]::Center
        $G.DrawString('307',$Face,$Ink,[Drawing.PointF]::new(128,114),$Format)
        $Face.Dispose()
        $Format.Dispose()
        $Mem=[IO.MemoryStream]::new()
        $Map.Save($Mem,[Drawing.Imaging.ImageFormat]::Png)
        $Frames+=,($Mem.ToArray())
        $Mem.Dispose()
    } finally {
        foreach($Item in $Pens){$Item.Dispose()}
        $G.Dispose()
        $Map.Dispose()
    }
}
$File=[IO.BinaryWriter]::new([IO.File]::Create($Output))
try {
    $File.Write([uint16]0)
    $File.Write([uint16]1)
    $File.Write([uint16]$Frames.Count)
    $Offset=6+16*$Frames.Count
    for($J=0;$J -lt $Frames.Count;$J++){
        $File.Write([byte]($Sizes[$J]%256))
        $File.Write([byte]($Sizes[$J]%256))
        $File.Write([uint16]0)
        $File.Write([uint16]1)
        $File.Write([uint16]32)
        $File.Write([uint32]$Frames[$J].Length)
        $File.Write([uint32]$Offset)
        $Offset+=$Frames[$J].Length
    }
    foreach($Bytes in $Frames){$File.Write([byte[]]$Bytes)}
} finally {$File.Dispose()}
