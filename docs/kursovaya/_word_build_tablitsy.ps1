# Build tablitsy-swaga via Microsoft Word COM — visible black TNR 12 text.
# Nested PowerShell arrays flatten; use hashtables for rows.
$ErrorActionPreference = "Stop"

$repo = "C:\Users\batma\Projects\kurscach\docs\kursovaya"
$desktop = "C:\Users\batma\Desktop\Swaga-kursovaya-screens"
$store = "C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\docs"
$storeMedia = "C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
$repoMedia = Join-Path $repo "media"
New-Item -ItemType Directory -Force -Path $desktop, $store, $storeMedia, (Join-Path $storeMedia "kursovaya"), $repoMedia | Out-Null

$RESULT = "пройдено -   провалено -   заблокировано -"

function New-Section([string]$Label) { return @{ Kind = "section"; Label = $Label } }
function New-Data([string]$Num, [string]$Action, [string]$Expected) {
  return @{ Kind = "data"; Num = $Num; Action = $Action; Expected = $Expected }
}

$tables = @(
  @{
    Num = 1
    Title = "Тест-кейс оформления заказа с доставкой в ПВЗ"
    Func = "Функция: Checkout — ПВЗ Яндекс Маркет"
    Extra = $null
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

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

Get-Process WINWORD -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Add()
$doc.PageSetup.TopMargin = $word.CentimetersToPoints(2)
$doc.PageSetup.BottomMargin = $word.CentimetersToPoints(2)
$doc.PageSetup.LeftMargin = $word.CentimetersToPoints(3)
$doc.PageSetup.RightMargin = $word.CentimetersToPoints(1.5)

$sel = $word.Selection
$sel.Font.Name = "Times New Roman"
$sel.Font.Size = 14
$sel.Font.Color = 0
$sel.Font.Bold = $true
$sel.ParagraphFormat.Alignment = 1
$sel.TypeText("Таблицы тест-кейсов ИС «Swaga» (раздел 3.2)")
$sel.TypeParagraph()
$sel.Font.Bold = $false
$sel.Font.Size = 12
$sel.ParagraphFormat.Alignment = 0
$sel.TypeText("Скопируйте таблицу в пояснительную записку (образец «Зелёная полка»).")
$sel.TypeParagraph()
$sel.TypeParagraph()

foreach ($spec in $tables) {
  Write-Output ("BUILD table " + $spec.Num + " rows=" + $spec.Rows.Count)
  $sel.Font.Name = "Times New Roman"
  $sel.Font.Size = 14
  $sel.Font.Color = 0
  $sel.ParagraphFormat.Alignment = 1
  $sel.TypeText("Таблица $($spec.Num)")
  $sel.TypeParagraph()
  $sel.TypeText([string]$spec.Title)
  $sel.TypeParagraph()
  $sel.ParagraphFormat.Alignment = 0
  $sel.Font.Size = 12
  $sel.TypeText([string]$spec.Func)
  $sel.TypeParagraph()
  if ($spec.Extra) {
    $sel.TypeText([string]$spec.Extra)
    $sel.TypeParagraph()
  }

  $rowCount = 1 + $spec.Rows.Count
  $tbl = $doc.Tables.Add($sel.Range, $rowCount, 4)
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
      for ($c = 1; $c -le 4; $c++) {
        Set-CellText $tbl.Cell($r, $c) ([string]$row.Label) $true $true
      }
    } else {
      Set-CellText $tbl.Cell($r, 1) ([string]$row.Num) $false $true
      Set-CellText $tbl.Cell($r, 2) ([string]$row.Action) $false $false
      Set-CellText $tbl.Cell($r, 3) ([string]$row.Expected) $false $false
      Set-CellText $tbl.Cell($r, 4) $RESULT $false $false
    }
    $r++
  }

  $after = $tbl.Range
  $after.Collapse(0) | Out-Null  # wdCollapseEnd
  $after.InsertParagraphAfter() | Out-Null
  $after.InsertParagraphAfter() | Out-Null
  $after.Collapse(0) | Out-Null
  $after.Select() | Out-Null
  $sel = $word.Selection
}

$primaryDocx = Join-Path $repo "tablitsy-swaga.docx"
$primaryRtf = Join-Path $repo "tablitsy-swaga.rtf"
foreach ($p in @($primaryDocx, $primaryRtf)) {
  if (Test-Path $p) { Remove-Item -Force $p }
}
$doc.SaveAs([string]$primaryDocx, 12)  # wdFormatXMLDocument
Write-Output "SAVED_DOCX size=$((Get-Item $primaryDocx).Length)"
$doc.SaveAs([string]$primaryRtf, 6)    # wdFormatRTF
Write-Output "SAVED_RTF size=$((Get-Item $primaryRtf).Length)"

$doc.Close($false)
$doc = $word.Documents.Open([string]$primaryDocx)
$word.Visible = $true
Start-Sleep -Seconds 1

$n = $doc.Tables.Count
Write-Output "WORD_TABLES=$n"
if ($n -ne 5) { throw "Expected 5 tables, got $n" }

# dump + verify
for ($i = 1; $i -le 5; $i++) {
  $t = $doc.Tables.Item($i)
  $sample = ($t.Cell(3,2).Range.Text -replace "`r|`a|`7","")
  Write-Output ("T$i rows=$($t.Rows.Count) cell3_2=[$sample]")
}
$t1 = $doc.Tables.Item(1).Range.Text
if ($t1 -notlike "*Вологда*") { throw "Table1 missing Вологда. Snippet=$($t1.Substring(0,[Math]::Min(200,$t1.Length)))" }
if ($t1 -notlike "*Действие*") { throw "Table1 missing header" }
Write-Output "VERIFY_OK"

[System.Windows.Forms.Clipboard]::Clear()
for ($i = 1; $i -le 5; $i++) {
  $table = $doc.Tables.Item($i)
  $table.Select()
  Start-Sleep -Milliseconds 400
  $word.Selection.CopyAsPicture() | Out-Null
  Start-Sleep -Milliseconds 700
  $img = $null
  for ($try = 0; $try -lt 5; $try++) {
    $img = [System.Windows.Forms.Clipboard]::GetImage()
    if ($img) { break }
    Start-Sleep -Milliseconds 400
  }
  if (-not $img) { throw "Clipboard empty for table $i" }
  $outs = @(
    (Join-Path $desktop "Таблица $i Word.png"),
    (Join-Path $desktop "table-0$i-word-proof.png"),
    (Join-Path $repoMedia "Таблица $i Word.png"),
    (Join-Path $repoMedia "table-0$i-word-proof.png"),
    (Join-Path $storeMedia "Таблица $i Word.png"),
    (Join-Path $storeMedia "kursovaya\Таблица $i Word.png")
  )
  foreach ($out in $outs) {
    $img.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
    Write-Output "SHOT $out size=$((Get-Item $out).Length)"
  }
  $img.Dispose()
  [System.Windows.Forms.Clipboard]::Clear()
}

$doc.Close($false)
$word.Quit()
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null

foreach ($folder in @($desktop, $store)) {
  Copy-Item -Force $primaryDocx (Join-Path $folder "tablitsy-swaga.docx")
  Copy-Item -Force $primaryRtf (Join-Path $folder "tablitsy-swaga.rtf")
  Write-Output "COPY docx/rtf -> $folder"
}

# TXT
$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine("Таблицы тест-кейсов ИС «Swaga» (раздел 3.2)")
[void]$sb.AppendLine("")
foreach ($spec in $tables) {
  [void]$sb.AppendLine("Таблица $($spec.Num)")
  [void]$sb.AppendLine([string]$spec.Title)
  [void]$sb.AppendLine([string]$spec.Func)
  if ($spec.Extra) { [void]$sb.AppendLine([string]$spec.Extra) }
  [void]$sb.AppendLine("")
  [void]$sb.AppendLine("№ | Действие | Ожидаемый результат | Результат теста")
  foreach ($row in $spec.Rows) {
    if ($row.Kind -eq "section") {
      $l = [string]$row.Label
      [void]$sb.AppendLine("$l | $l | $l | $l")
    } else {
      [void]$sb.AppendLine("$($row.Num) | $($row.Action) | $($row.Expected) | $RESULT")
    }
  }
  [void]$sb.AppendLine("")
  [void]$sb.AppendLine("")
}
$utf8bom = New-Object System.Text.UTF8Encoding $true
foreach ($folder in @($repo, $desktop, $store)) {
  $tp = Join-Path $folder "tablitsy-swaga.txt"
  [System.IO.File]::WriteAllText($tp, $sb.ToString(), $utf8bom)
  Write-Output "TXT $tp size=$((Get-Item $tp).Length)"
}

Write-Output "DONE"
