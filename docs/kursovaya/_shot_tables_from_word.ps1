# Export Word-built tablitsy to PDF, then PNG pages/tables via Python pymupdf.
$ErrorActionPreference = "Stop"
$repo = "C:\Users\batma\Projects\kurscach\docs\kursovaya"
$desktop = "C:\Users\batma\Desktop\Swaga-kursovaya-screens"
$storeDocs = "C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\docs"
$storeMedia = "C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
$repoMedia = Join-Path $repo "media"
$py = "C:\Users\batma\Projects\kurscach\fashion-store\backend\.venv\Scripts\python.exe"
$docx = Join-Path $repo "tablitsy-swaga.docx"
$pdf = Join-Path $desktop "_tablitsy-word-proof.pdf"

Get-Process WINWORD -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1

$word = New-Object -ComObject Word.Application
$word.Visible = $true
$word.DisplayAlerts = 0
$doc = $word.Documents.Open([string]$docx)
Start-Sleep -Seconds 1
if ($doc.Tables.Count -ne 5) { throw "tables=$($doc.Tables.Count)" }
$t1 = $doc.Tables.Item(1).Range.Text
if ($t1 -notlike "*Вологда*") { throw "missing content" }
Write-Output "WORD_OK tables=5 volo=yes"

# Per-table mini docs -> PDF -> clearer one-table screenshots
$tmpDir = Join-Path $env:TEMP "swaga-table-shots"
if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null

for ($i = 1; $i -le 5; $i++) {
  $mini = $word.Documents.Add()
  $mini.PageSetup.LeftMargin = $word.CentimetersToPoints(2)
  $mini.PageSetup.RightMargin = $word.CentimetersToPoints(1.5)
  $src = $doc.Tables.Item($i)
  $src.Range.Copy() | Out-Null
  Start-Sleep -Milliseconds 300
  $mini.Activate() | Out-Null
  $word.Selection.HomeKey(6) | Out-Null
  $word.Selection.Paste() | Out-Null
  Start-Sleep -Milliseconds 200
  # ensure black TNR on pasted content
  $mini.Content.Font.Name = "Times New Roman"
  $mini.Content.Font.Size = 12
  $mini.Content.Font.Color = 0
  $miniPdf = Join-Path $tmpDir ("table-{0:D2}.pdf" -f $i)
  $mini.ExportAsFixedFormat([string]$miniPdf, 17)
  $mini.Close($false)
  Write-Output "MINI_PDF $miniPdf size=$((Get-Item $miniPdf).Length)"
}

if (Test-Path $pdf) { Remove-Item -Force $pdf }
$doc.ExportAsFixedFormat([string]$pdf, 17)
Write-Output "FULL_PDF $pdf size=$((Get-Item $pdf).Length)"
$doc.Close($false)
$word.Quit()
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null

# Render mini PDFs to PNG
& $py -c @"
from pathlib import Path
import pymupdf as fitz

tmp = Path(r'$tmpDir')
outs_dirs = [
    Path(r'$desktop'),
    Path(r'$repoMedia'),
    Path(r'$storeMedia'),
    Path(r'$storeMedia') / 'kursovaya',
]
for d in outs_dirs:
    d.mkdir(parents=True, exist_ok=True)

for i in range(1, 6):
    pdf = tmp / f'table-{i:02d}.pdf'
    doc = fitz.open(pdf)
    page = doc[0]
    # tight clip around content
    pix = page.get_pixmap(matrix=fitz.Matrix(2.5, 2.5), alpha=False)
    names = [
        f'Таблица {i} Word.png',
        f'table-{i:02d}-word-proof.png',
    ]
    for folder in outs_dirs:
        for name in names:
            path = folder / name
            pix.save(str(path))
            print('SHOT', path, path.stat().st_size)
    doc.close()
print('DONE_SHOTS')
"@

# Sync DOCX/RTF/TXT copies
foreach ($folder in @($desktop, $storeDocs)) {
  Copy-Item -Force $docx (Join-Path $folder "tablitsy-swaga.docx")
  Copy-Item -Force (Join-Path $repo "tablitsy-swaga.rtf") (Join-Path $folder "tablitsy-swaga.rtf")
  Copy-Item -Force (Join-Path $repo "tablitsy-swaga.txt") (Join-Path $folder "tablitsy-swaga.txt") -ErrorAction SilentlyContinue
  Write-Output "SYNC $folder"
}
Write-Output "DONE"
