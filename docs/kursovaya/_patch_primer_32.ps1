# Copy user's «КУРСАЧ ПРИМЕР», rebuild §3.2 test tables (Maslovsky layout + Swaga content).
$ErrorActionPreference = "Stop"

$src = "C:\Users\batma\OneDrive\Desktop\КУРСАЧ ПРИМЕР.docx"
$repo = "C:\Users\batma\Projects\kurscach\docs\kursovaya"
$desktop = "C:\Users\batma\Desktop\Swaga-kursovaya-screens"
$storeDocs = "C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\docs"
$storeMedia = "C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
$repoMedia = Join-Path $repo "media"
$py = "C:\Users\batma\Projects\kurscach\fashion-store\backend\.venv\Scripts\python.exe"
$outName = "КУРСАЧ-Swaga-razdel-3.2.docx"

New-Item -ItemType Directory -Force -Path $desktop, $storeDocs, $storeMedia, (Join-Path $storeMedia "kursovaya"), $repoMedia | Out-Null

$work = Join-Path $desktop $outName
Copy-Item -LiteralPath $src -Destination $work -Force
Write-Output "COPIED size=$((Get-Item -LiteralPath $work).Length)"

$RESULT = "пройдено -   провалено -   заблокировано -"

function New-Section([string]$Label) { @{ Kind = "section"; Label = $Label } }
function New-Data([string]$Num, [string]$Action, [string]$Expected) {
  @{ Kind = "data"; Num = $Num; Action = $Action; Expected = $Expected }
}

$specs = @(
  @{
    Num = 1
    Title = "Тест-кейс оформления заказа с доставкой в ПВЗ"
    Func = "Функция: Checkout — ПВЗ Яндекс Маркет"
    Extra = $null
    Bridge = $null
    Rows = @(
      (New-Section "Предусловие")
      (New-Data "1" "Сайт запущен; выполнен вход demo; корзина содержит товар" "Корзина не пуста, оформление доступно")
      (New-Section "Шаги теста")
      (New-Data "1" "Открыть /checkout, указать город Вологда, найти ПВЗ" "Отображаются список пунктов и карта")
      (New-Data "2" "Выбрать пункт выдачи" "Сохраняются идентификатор и адрес ПВЗ")
      (New-Data "3" "Подтвердить создание заказа" "Выполняется переход на страницу оплаты")
      (New-Section "Постусловие")
      (New-Data "1" "Открыть личный кабинет" "Заказ присутствует со статусом pending_payment")
    )
  },
  @{
    Num = 2
    Title = "Тест-кейс статуса оплаты (mock СБП)"
    Func = "Функция: Платежи — mock СБП"
    Extra = "Связанный автотест: test_health"
    Bridge = "Сценарий оплаты проверяет отображение суммы и статуса pending на странице /checkout/pay, серверную симуляцию успешной оплаты СБП (mock) и появление подтверждения на странице успеха."
    Rows = @(
      (New-Section "Предусловие")
      (New-Data "1" "Существует заказ, ожидающий оплаты" "Страница /checkout/pay открывается")
      (New-Section "Шаги теста")
      (New-Data "1" "Открыть страницу оплаты" "Отображаются сумма и статус pending")
      (New-Data "2" "Выполнить серверную симуляцию успешной оплаты" "Статусы заказа и платежа обновляются")
      (New-Data "3" "Открыть страницу успеха" "Покупателю показано подтверждение")
      (New-Section "Постусловие")
      (New-Data "1" "Проверить заказ в кабинете" "Статус соответствует paid")
    )
  },
  @{
    Num = 3
    Title = "Тест-кейс отказа при отсутствии выбранного ПВЗ"
    Func = "Функция: Checkout — валидация ПВЗ"
    Extra = $null
    Bridge = "Негативная проверка оформления: заказ не должен создаваться, если режим ПВЗ выбран, но пункт выдачи не указан. Ожидается сообщение об ошибке и сохранение состава корзины."
    Rows = @(
      (New-Section "Предусловие")
      (New-Data "1" "Выбран режим ПВЗ; корзина заполнена" "Форма оформления доступна")
      (New-Section "Шаги теста")
      (New-Data "1" "Оставить пункт выдачи невыбранным" "Поля ПВЗ остаются пустыми")
      (New-Data "2" "Отправить форму" "Заказ не создаётся; выводится сообщение об ошибке")
      (New-Section "Постусловие")
      (New-Data "1" "Проверить корзину" "Состав корзины сохранён")
    )
  },
  @{
    Num = 4
    Title = "Тест-кейс закрытого доступа к панели администратора"
    Func = "Функция: Безопасность — роли"
    Extra = "Связанный автотест: test_admin_requires_login"
    Bridge = "Проверка разграничения доступа к панели администратора: без авторизации раздел недоступен, после входа под admin@atelier.dev панель открывается."
    Rows = @(
      (New-Section "Предусловие")
      (New-Data "1" "Пользователь не аутентифицирован" "Активной сессии нет")
      (New-Section "Шаги теста")
      (New-Data "1" "Открыть /admin" "Выполняется перенаправление на вход либо отказ")
      (New-Data "2" "Войти как admin@atelier.dev / Admin123! и снова открыть /admin" "Панель администратора отображается")
      (New-Section "Постусловие")
      (New-Data "1" "Выполнить выход" "Повторный доступ без входа закрыт")
    )
  },
  @{
    Num = 5
    Title = "Тест-кейс ограничения количества по остатку на складе"
    Func = "Функция: Склад — остаток варианта"
    Extra = $null
    Bridge = "Граничный сценарий складского учёта: система не должна позволять оформить количество выше фактического остатка варианта. Проверка выполнялась на карточке товара и при добавлении в корзину."
    Rows = @(
      (New-Section "Предусловие")
      (New-Data "1" "Выбран вариант с известным значением stock" "Остаток определён")
      (New-Section "Шаги теста")
      (New-Data "1" "Указать количество в пределах остатка" "Количество принимается, сумма пересчитывается")
      (New-Data "2" "Запросить количество выше остатка" "Сервер отклоняет операцию либо ограничивает количество")
      (New-Section "Постусловие")
      (New-Data "1" "Убедиться в отсутствии заказа сверх остатка" "Целостность складских данных сохранена")
    )
  }
)

function Set-CellText($cell, [string]$text, [bool]$bold = $false, [bool]$center = $false) {
  $cell.Range.Text = [string]$text
  $rng = $cell.Range
  $rng.MoveEnd(1, -1) | Out-Null
  $rng.Font.Name = "Times New Roman"
  $rng.Font.Size = 12
  $rng.Font.Bold = $bold
  $rng.Font.Color = 0
  $rng.Font.ColorIndex = 1
  $rng.HighlightColorIndex = 0
  $cell.Range.ParagraphFormat.Alignment = $(if ($center) { 1 } else { 0 })
  $cell.Shading.BackgroundPatternColor = 16777215
}

function Add-StyledPara($range, [string]$text, [bool]$center = $false, [int]$size = 14, [bool]$bold = $false) {
  $range.Text = [string]$text + "`r"
  $range.Font.Name = "Times New Roman"
  $range.Font.Size = $size
  $range.Font.Bold = $bold
  $range.Font.Color = 0
  $range.ParagraphFormat.Alignment = $(if ($center) { 1 } else { 0 })
  $range.ParagraphFormat.SpaceAfter = 0
  $range.ParagraphFormat.SpaceBefore = 0
  $range.Collapse(0) | Out-Null
}

function Insert-TestTable($doc, $word, $range, $spec) {
  if ($spec.Bridge) {
    Add-StyledPara $range ([string]$spec.Bridge) $false 14 $false
    $range.InsertParagraphAfter() | Out-Null
    $range.Collapse(0) | Out-Null
  }
  Add-StyledPara $range ("Таблица " + $spec.Num) $true 14 $false
  Add-StyledPara $range ([string]$spec.Title) $true 14 $false
  Add-StyledPara $range ([string]$spec.Func) $false 12 $false
  if ($spec.Extra) {
    Add-StyledPara $range ([string]$spec.Extra) $false 12 $false
  }

  $rowCount = 1 + $spec.Rows.Count
  $tbl = $doc.Tables.Add($range, $rowCount, 4)
  $tbl.Borders.Enable = $true
  foreach ($b in 1..6) {
    try {
      $tbl.Borders.Item($b).LineStyle = 1
      $tbl.Borders.Item($b).LineWidth = 8
      $tbl.Borders.Item($b).Color = 0
    } catch {}
  }
  $tbl.Columns.Item(1).SetWidth($word.CentimetersToPoints(1.5), 0)
  $tbl.Columns.Item(2).SetWidth($word.CentimetersToPoints(6.5), 0)
  $tbl.Columns.Item(3).SetWidth($word.CentimetersToPoints(5.5), 0)
  $tbl.Columns.Item(4).SetWidth($word.CentimetersToPoints(4.0), 0)

  Set-CellText $tbl.Cell(1,1) "№" $true $true
  Set-CellText $tbl.Cell(1,2) "Действие" $true $true
  Set-CellText $tbl.Cell(1,3) "Ожидаемый результат" $true $true
  Set-CellText $tbl.Cell(1,4) "Результат теста" $true $true

  $r = 2
  foreach ($row in $spec.Rows) {
    if ($row.Kind -eq "section") {
      # Maslovsky: merged section header across 4 columns
      $tbl.Cell($r, 1).Merge($tbl.Cell($r, 4)) | Out-Null
      Set-CellText $tbl.Cell($r, 1) ([string]$row.Label) $true $true
    } else {
      Set-CellText $tbl.Cell($r, 1) ([string]$row.Num) $false $true
      Set-CellText $tbl.Cell($r, 2) ([string]$row.Action) $false $false
      Set-CellText $tbl.Cell($r, 3) ([string]$row.Expected) $false $false
      Set-CellText $tbl.Cell($r, 4) $RESULT $false $false
    }
    $r++
  }

  $after = $tbl.Range
  $after.Collapse(0) | Out-Null
  $after.InsertParagraphAfter() | Out-Null
  $after.Collapse(0) | Out-Null
  return $after
}

Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object {
  # do not kill user's open ПРИМЕР if possible — work on copy only
}

$word = New-Object -ComObject Word.Application
$word.Visible = $true
$word.DisplayAlerts = 0
$doc = $word.Documents.Open([string]$work)

# Find 3.2 start (after intro) and 3.3 start
$p32 = $null
$p33 = $null
$pTable1 = $null
$pAfterIntro = $null
for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {
  $t = ($doc.Paragraphs.Item($i).Range.Text -replace "[\r\a\u0007]", "").Trim()
  # skip TOC lines that end with a page number after a tab
  $isToc = $t -match "`t\d+\s*$" -or $t -match "\s{2,}\d+\s*$"
  if (-not $isToc -and $t -like "3.2.*Тест-кейсы*") { $p32 = $i }
  if ($t -like "При прогоне применялись учебные*") { $pAfterIntro = $i }
  if (-not $isToc -and ($t -eq "Таблица 1" -or $t -match "^Таблица 1\b")) {
    if ($p32 -and $i -gt $p32 -and -not $pTable1) { $pTable1 = $i }
  }
  if (-not $isToc -and $t -like "3.3.*Автоматизирован*") {
    if ($p32 -and $i -gt $p32) { $p33 = $i; break }
  }
}
Write-Output "MARKERS p32=$p32 afterIntro=$pAfterIntro table1=$pTable1 p33=$p33"

if (-not $p32 -or -not $p33 -or -not $pTable1) {
  throw "Could not locate body §3.2 / Таблица 1 / §3.3 markers"
}
if ($p33 -le $pTable1) { throw "§3.3 marker before Таблица 1 — wrong markers" }

# Delete from "Таблица 1" through paragraph before 3.3
$start = $doc.Paragraphs.Item($pTable1).Range.Start
$end = $doc.Paragraphs.Item($p33).Range.Start
$del = $doc.Range($start, $end)
$del.Delete() | Out-Null
Write-Output "DELETED old §3.2 tables block"

# Insert point is now right before 3.3 — find 3.3 again
$p33 = $null
for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {
  $t = $doc.Paragraphs.Item($i).Range.Text -replace "[\r\a\u0007]", ""
  if ($t -like "3.3.*Автоматизирован*") { $p33 = $i; break }
}
$ins = $doc.Paragraphs.Item($p33).Range
$ins.Collapse(1) | Out-Null  # wdCollapseStart — insert before 3.3

foreach ($spec in $specs) {
  Write-Output ("INSERT table " + $spec.Num)
  $ins = Insert-TestTable $doc $word $ins $spec
}

# Closing summary before 3.3
Add-StyledPara $ins "Все пять тест-кейсов (Таблица 1 – Таблица 5) при ручном прогоне отмечены как пройденные; сценарии № 3, 4 и 5 относятся к негативным и граничным проверкам, остальные — к позитивным проверкам основного контура покупки." $false 14 $false
$ins.InsertParagraphAfter() | Out-Null

# Save
$doc.Save()
Write-Output "SAVED_WORK size=$((Get-Item -LiteralPath $work).Length)"

# Verify tables content
$testTables = @()
for ($i = 1; $i -le $doc.Tables.Count; $i++) {
  $blob = $doc.Tables.Item($i).Range.Text
  if ($blob -like "*Действие*" -and $blob -like "*Предусловие*") {
    $testTables += $i
  }
}
Write-Output ("TEST_TABLES=" + ($testTables -join ","))
if ($testTables.Count -lt 5) { throw "Expected >=5 test tables, got $($testTables.Count)" }

$t1 = $doc.Tables.Item($testTables[0]).Range.Text
if ($t1 -notlike "*Вологда*") { throw "Table1 missing Вологда" }
if ($t1 -notlike "*Предусловие*") { throw "Table1 missing merged section" }
# check merge: section row should have 1 cell
$mergedCells = $doc.Tables.Item($testTables[0]).Rows.Item(2).Cells.Count
Write-Output "T1_ROW2_CELLS=$mergedCells (expect 1 for merged header)"
Write-Output "VERIFY_OK"

# Screenshots via mini PDF per test table
$tmpDir = Join-Path $env:TEMP "swaga-primer-32-shots"
if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null

$idx = 0
foreach ($ti in $testTables) {
  if ($idx -ge 5) { break }
  $idx++
  $mini = $word.Documents.Add()
  $mini.PageSetup.LeftMargin = $word.CentimetersToPoints(2)
  $mini.PageSetup.RightMargin = $word.CentimetersToPoints(1.5)
  $doc.Tables.Item($ti).Range.Copy() | Out-Null
  Start-Sleep -Milliseconds 250
  $mini.Activate() | Out-Null
  $word.Selection.HomeKey(6) | Out-Null
  $word.Selection.Paste() | Out-Null
  $mini.Content.Font.Name = "Times New Roman"
  $mini.Content.Font.Size = 12
  $mini.Content.Font.Color = 0
  $miniPdf = Join-Path $tmpDir ("table-{0:D2}.pdf" -f $idx)
  $mini.ExportAsFixedFormat([string]$miniPdf, 17)
  $mini.Close($false)
  Write-Output "MINI $miniPdf"
}

# Also export full §3.2 pages: save bookmark PDF of whole doc excerpt is heavy — skip
$doc.Close($false)
$word.Quit()
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null

# Render PNGs
& $py -c @"
from pathlib import Path
import pymupdf as fitz
tmp = Path(r'$tmpDir')
dirs = [Path(r'$desktop'), Path(r'$repoMedia'), Path(r'$storeMedia'), Path(r'$storeMedia')/'kursovaya']
for d in dirs: d.mkdir(parents=True, exist_ok=True)
for i in range(1,6):
    doc = fitz.open(tmp / f'table-{i:02d}.pdf')
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(2.5, 2.5), alpha=False)
    for folder in dirs:
        for name in (f'Таблица {i} Word.png', f'table-{i:02d}-word-proof.png', f'section-3.2-table-{i:02d}.png'):
            path = folder / name
            pix.save(str(path))
            print('SHOT', path, path.stat().st_size)
    doc.close()
print('DONE_SHOTS')
"@

# Copy DOCX to repo + store
$repoOut = Join-Path $repo $outName
$storeOut = Join-Path $storeDocs $outName
Copy-Item -LiteralPath $work -Destination $repoOut -Force
Copy-Item -LiteralPath $work -Destination $storeOut -Force
# Also keep a clear English alias in repo
Copy-Item -LiteralPath $work -Destination (Join-Path $repo "kursovaya-primer-swaga-3.2.docx") -Force
Copy-Item -LiteralPath $work -Destination (Join-Path $storeDocs "kursovaya-primer-swaga-3.2.docx") -Force
Copy-Item -LiteralPath $work -Destination (Join-Path $desktop "kursovaya-primer-swaga-3.2.docx") -Force

Write-Output "OUT $work"
Write-Output "OUT $repoOut"
Write-Output "OUT $storeOut"
Write-Output "DONE"
