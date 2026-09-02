param(
    [string]$SourcePath,
    [string]$OutputPath
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($SourcePath)) {
    $docsPath = Join-Path $PSScriptRoot '..\Docs'
    $sourceCandidate = Get-ChildItem -LiteralPath $docsPath -Filter 'SoulLikeGame_*_v0.1.md' -File | Select-Object -First 1
    if ($null -eq $sourceCandidate) {
        throw "No project-plan Markdown file found under: $docsPath"
    }
    $SourcePath = $sourceCandidate.FullName
}
if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $OutputPath = [System.IO.Path]::ChangeExtension($SourcePath, '.docx')
}

function ConvertTo-XmlText {
    param([string]$Text)

    if ($null -eq $Text) { return '' }
    return [System.Security.SecurityElement]::Escape($Text)
}

function ConvertTo-PlainMarkdownText {
    param([string]$Text)

    $result = $Text
    $result = [regex]::Replace($result, '\[([^\]]+)\]\(([^\)]+)\)', '$1 ($2)')
    $result = $result.Replace('**', '').Replace('`', '')
    return $result.Trim()
}

function New-RunXml {
    param(
        [string]$Text,
        [switch]$Bold,
        [string]$Font = 'Malgun Gothic',
        [int]$Size = 21,
        [string]$Color = '222222'
    )

    $properties = "<w:rFonts w:ascii=`"$Font`" w:eastAsia=`"$Font`" w:hAnsi=`"$Font`"/><w:sz w:val=`"$Size`"/><w:szCs w:val=`"$Size`"/><w:color w:val=`"$Color`"/>"
    if ($Bold) { $properties += '<w:b/><w:bCs/>' }
    $escaped = ConvertTo-XmlText $Text
    return "<w:r><w:rPr>$properties</w:rPr><w:t xml:space=`"preserve`">$escaped</w:t></w:r>"
}

function New-ParagraphXml {
    param(
        [string]$Text,
        [string]$Style = 'Normal',
        [string]$Align = 'left',
        [switch]$Bold,
        [switch]$KeepNext,
        [string]$Prefix = '',
        [string]$Shading = ''
    )

    $plain = ConvertTo-PlainMarkdownText $Text
    $paragraphProperties = "<w:pStyle w:val=`"$Style`"/><w:jc w:val=`"$Align`"/>"
    if ($KeepNext) { $paragraphProperties += '<w:keepNext/>' }
    if ($Shading) { $paragraphProperties += "<w:shd w:val=`"clear`" w:color=`"auto`" w:fill=`"$Shading`"/>" }
    $run = New-RunXml -Text ($Prefix + $plain) -Bold:$Bold
    return "<w:p><w:pPr>$paragraphProperties</w:pPr>$run</w:p>"
}

function New-TableXml {
    param([string[]]$Rows)

    $parsedRows = New-Object System.Collections.Generic.List[object]
    foreach ($row in $Rows) {
        $trimmed = $row.Trim().Trim('|')
        if ($trimmed -match '^\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+$') { continue }
        $cells = @($trimmed.Split('|') | ForEach-Object { ConvertTo-PlainMarkdownText $_ })
        $parsedRows.Add($cells)
    }

    if ($parsedRows.Count -eq 0) { return '' }

    $builder = [System.Text.StringBuilder]::new()
    [void]$builder.Append('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>')
    for ($rowIndex = 0; $rowIndex -lt $parsedRows.Count; $rowIndex++) {
        [void]$builder.Append('<w:tr>')
        foreach ($cell in $parsedRows[$rowIndex]) {
            $fill = if ($rowIndex -eq 0) { '253858' } else { 'FFFFFF' }
            $color = if ($rowIndex -eq 0) { 'FFFFFF' } else { '222222' }
            $bold = $rowIndex -eq 0
            $run = New-RunXml -Text $cell -Bold:$bold -Size 19 -Color $color
            [void]$builder.Append("<w:tc><w:tcPr><w:tcW w:w=`"0`" w:type=`"auto`"/><w:shd w:val=`"clear`" w:fill=`"$fill`"/><w:tcMar><w:top w:w=`"90`" w:type=`"dxa`"/><w:left w:w=`"100`" w:type=`"dxa`"/><w:bottom w:w=`"90`" w:type=`"dxa`"/><w:right w:w=`"100`" w:type=`"dxa`"/></w:tcMar></w:tcPr><w:p><w:pPr><w:spacing w:after=`"0`"/></w:pPr>$run</w:p></w:tc>")
        }
        [void]$builder.Append('</w:tr>')
    }
    [void]$builder.Append('</w:tbl><w:p/>')
    return $builder.ToString()
}

$resolvedSource = [System.IO.Path]::GetFullPath($SourcePath)
$resolvedOutput = [System.IO.Path]::GetFullPath($OutputPath)
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))

if (-not $resolvedOutput.StartsWith($projectRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Output path must stay inside the project: $resolvedOutput"
}
if (-not (Test-Path -LiteralPath $resolvedSource -PathType Leaf)) {
    throw "Source document not found: $resolvedSource"
}

$lines = @(Get-Content -LiteralPath $resolvedSource -Encoding UTF8)
$body = [System.Text.StringBuilder]::new()
$inCodeBlock = $false
$tableRows = New-Object System.Collections.Generic.List[string]

function Flush-Table {
    if ($tableRows.Count -gt 0) {
        [void]$body.Append((New-TableXml -Rows $tableRows.ToArray()))
        $tableRows.Clear()
    }
}

foreach ($line in $lines) {
    if ($line.TrimStart().StartsWith('|')) {
        $tableRows.Add($line)
        continue
    }
    Flush-Table

    if ($line.Trim().StartsWith('```')) {
        $inCodeBlock = -not $inCodeBlock
        continue
    }
    if ($inCodeBlock) {
        $run = New-RunXml -Text $line -Font 'Consolas' -Size 18 -Color '1F2937'
        [void]$body.Append("<w:p><w:pPr><w:pStyle w:val=`"CodeBlock`"/><w:shd w:val=`"clear`" w:fill=`"F3F4F6`"/><w:spacing w:after=`"0`"/></w:pPr>$run</w:p>")
        continue
    }

    if ($line -match '^# (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $Matches[1] -Style 'Title' -Align 'center' -Bold -KeepNext))
    }
    elseif ($line -match '^## (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $Matches[1] -Style 'Heading1' -Bold -KeepNext))
    }
    elseif ($line -match '^### (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $Matches[1] -Style 'Heading2' -Bold -KeepNext))
    }
    elseif ($line -match '^#### (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $Matches[1] -Style 'Heading3' -Bold -KeepNext))
    }
    elseif ($line -match '^---+$') {
        [void]$body.Append('<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="AAB4C3"/></w:pBdr><w:spacing w:after="160"/></w:pPr></w:p>')
    }
    elseif ($line -match '^\s*[-*] (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $Matches[1] -Style 'ListParagraph' -Prefix '• '))
    }
    elseif ($line -match '^\s*\d+\. (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $line.Trim() -Style 'ListParagraph'))
    }
    elseif ($line -match '^> (.+)$') {
        [void]$body.Append((New-ParagraphXml -Text $Matches[1] -Style 'Quote' -Shading 'EEF3F8'))
    }
    elseif ([string]::IsNullOrWhiteSpace($line)) {
        [void]$body.Append('<w:p/>')
    }
    else {
        [void]$body.Append((New-ParagraphXml -Text $line))
    }
}
Flush-Table

$documentXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    $($body.ToString())
    <w:sectPr>
      <w:footerReference w:type="default" r:id="rId1"/>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>
"@

$stylesXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Malgun Gothic" w:eastAsia="Malgun Gothic" w:hAnsi="Malgun Gothic"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="ko-KR" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="320" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="480" w:after="360"/><w:jc w:val="center"/></w:pPr><w:rPr><w:rFonts w:ascii="Malgun Gothic" w:eastAsia="Malgun Gothic"/><w:b/><w:color w:val="172B4D"/><w:sz w:val="42"/><w:szCs w:val="42"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="360" w:after="160"/><w:outlineLvl w:val="0"/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="5" w:color="4C6B9B"/></w:pBdr></w:pPr><w:rPr><w:b/><w:color w:val="172B4D"/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="280" w:after="100"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:color w:val="254D7A"/><w:sz w:val="25"/><w:szCs w:val="25"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="220" w:after="80"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/><w:color w:val="365F91"/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="360" w:hanging="220"/><w:spacing w:after="60"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="360" w:right="360"/><w:spacing w:before="120" w:after="120"/></w:pPr><w:rPr><w:i/><w:color w:val="44546A"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="CodeBlock"><w:name w:val="Code Block"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="240" w:right="240"/><w:spacing w:before="0" w:after="0"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:eastAsia="Malgun Gothic" w:hAnsi="Consolas"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
  <w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:color="B8C2CC"/><w:left w:val="single" w:sz="4" w:color="B8C2CC"/><w:bottom w:val="single" w:sz="4" w:color="B8C2CC"/><w:right w:val="single" w:sz="4" w:color="B8C2CC"/><w:insideH w:val="single" w:sz="4" w:color="D7DEE7"/><w:insideV w:val="single" w:sz="4" w:color="D7DEE7"/></w:tblBorders></w:tblPr></w:style>
</w:styles>
'@

$contentTypesXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>
'@

$packageRelsXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>
'@

$documentRelsXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
</Relationships>
'@

$footerXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:color w:val="7A869A"/><w:sz w:val="18"/></w:rPr><w:t>SoulLikeGame Project Plan  |  </w:t></w:r><w:fldSimple w:instr="PAGE"><w:r><w:rPr><w:color w:val="7A869A"/><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple></w:p>
</w:ftr>
'@

$settingsXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:zoom w:percent="100"/><w:defaultTabStop w:val="720"/><w:compat/></w:settings>
'@

$timestamp = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ')
$coreXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>SoulLikeGame Project Plan</dc:title><dc:subject>Unreal Engine Soulslike Action RPG Project Plan</dc:subject><dc:creator>SoulLikeGame Project</dc:creator><cp:lastModifiedBy>OpenAI Codex</cp:lastModifiedBy><dcterms:created xsi:type="dcterms:W3CDTF">$timestamp</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">$timestamp</dcterms:modified></cp:coreProperties>
"@

$appXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>OpenAI Codex</Application><AppVersion>1.0</AppVersion></Properties>
'@

$tempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("SoulLikeGameDocx_" + [Guid]::NewGuid().ToString('N'))
$outputDirectory = Split-Path -Parent $resolvedOutput
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $tempDir '_rels') -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $tempDir 'word\_rels') -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $tempDir 'docProps') -Force | Out-Null
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null

try {
    [System.IO.File]::WriteAllText((Join-Path $tempDir '[Content_Types].xml'), $contentTypesXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir '_rels\.rels'), $packageRelsXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'word\document.xml'), $documentXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'word\styles.xml'), $stylesXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'word\settings.xml'), $settingsXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'word\footer1.xml'), $footerXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'word\_rels\document.xml.rels'), $documentRelsXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'docProps\core.xml'), $coreXml, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText((Join-Path $tempDir 'docProps\app.xml'), $appXml, [System.Text.UTF8Encoding]::new($false))

    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    if (Test-Path -LiteralPath $resolvedOutput) {
        Remove-Item -LiteralPath $resolvedOutput -Force
    }
    $outputStream = [System.IO.File]::Open($resolvedOutput, [System.IO.FileMode]::CreateNew)
    $archive = [System.IO.Compression.ZipArchive]::new($outputStream, [System.IO.Compression.ZipArchiveMode]::Create, $false)
    try {
        foreach ($file in Get-ChildItem -LiteralPath $tempDir -File -Recurse) {
            $relativePath = $file.FullName.Substring($tempDir.Length).TrimStart('\', '/').Replace('\', '/')
            $entry = $archive.CreateEntry($relativePath, [System.IO.Compression.CompressionLevel]::Optimal)
            $entryStream = $entry.Open()
            $fileStream = [System.IO.File]::OpenRead($file.FullName)
            try {
                $fileStream.CopyTo($entryStream)
            }
            finally {
                $fileStream.Dispose()
                $entryStream.Dispose()
            }
        }
    }
    finally {
        $archive.Dispose()
        $outputStream.Dispose()
    }
}
finally {
    if (Test-Path -LiteralPath $tempDir) {
        Remove-Item -LiteralPath $tempDir -Recurse -Force
    }
}

$created = Get-Item -LiteralPath $resolvedOutput
Write-Output "Created: $($created.FullName)"
Write-Output "Size: $($created.Length) bytes"
