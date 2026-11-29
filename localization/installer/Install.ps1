Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$root = $PSScriptRoot
[System.Windows.Forms.Application]::EnableVisualStyles()

$form = New-Object System.Windows.Forms.Form
$form.Text = 'Dark Sun: Shattered Lands - русский установщик 0.99.1'
$form.Size = New-Object System.Drawing.Size(700, 520)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.MinimizeBox = $false

$srcLabel = New-Object System.Windows.Forms.Label
$srcLabel.Text = 'Папка игры Dark Sun (GOG/retail 1.10):'
$srcLabel.Location = New-Object System.Drawing.Point(12, 15)
$srcLabel.AutoSize = $true
$form.Controls.Add($srcLabel)

$srcBox = New-Object System.Windows.Forms.TextBox
$srcBox.Location = New-Object System.Drawing.Point(12, 38)
$srcBox.Size = New-Object System.Drawing.Size(560, 24)
$form.Controls.Add($srcBox)
$srcBrowse = New-Object System.Windows.Forms.Button
$srcBrowse.Text = '...'
$srcBrowse.Location = New-Object System.Drawing.Point(580, 36)
$srcBrowse.Size = New-Object System.Drawing.Size(90, 28)
$form.Controls.Add($srcBrowse)

$dstLabel = New-Object System.Windows.Forms.Label
$dstLabel.Text = 'Куда установить:'
$dstLabel.Location = New-Object System.Drawing.Point(12, 75)
$dstLabel.AutoSize = $true
$form.Controls.Add($dstLabel)

$dstBox = New-Object System.Windows.Forms.TextBox
$dstBox.Location = New-Object System.Drawing.Point(12, 98)
$dstBox.Size = New-Object System.Drawing.Size(560, 24)
$dstBox.Text = (Join-Path $env:USERPROFILE 'Games\DarkSun-RU')
$form.Controls.Add($dstBox)
$dstBrowse = New-Object System.Windows.Forms.Button
$dstBrowse.Text = '...'
$dstBrowse.Location = New-Object System.Drawing.Point(580, 96)
$dstBrowse.Size = New-Object System.Drawing.Size(90, 28)
$form.Controls.Add($dstBrowse)

$dos = New-Object System.Windows.Forms.CheckBox
$dos.Text = 'DOSBox-версия (GAME + ярлык)'
$dos.Location = New-Object System.Drawing.Point(12, 135)
$dos.AutoSize = $true
$dos.Checked = $true
$form.Controls.Add($dos)

$ynt = New-Object System.Windows.Forms.CheckBox
$ynt.Text = 'yuan-ti (движок + ярлык)'
$ynt.Location = New-Object System.Drawing.Point(12, 160)
$ynt.AutoSize = $true
$ynt.Checked = $true
$form.Controls.Add($ynt)

$status = New-Object System.Windows.Forms.Label
$status.Text = 'Выберите папку игры и нажмите «Установить».'
$status.Location = New-Object System.Drawing.Point(12, 195)
$status.Size = New-Object System.Drawing.Size(660, 22)
$form.Controls.Add($status)

$log = New-Object System.Windows.Forms.TextBox
$log.Location = New-Object System.Drawing.Point(12, 220)
$log.Size = New-Object System.Drawing.Size(660, 220)
$log.Multiline = $true
$log.ScrollBars = 'Vertical'
$log.ReadOnly = $true
$log.Font = New-Object System.Drawing.Font('Consolas', 9)
$form.Controls.Add($log)

$install = New-Object System.Windows.Forms.Button
$install.Text = 'Установить'
$install.Location = New-Object System.Drawing.Point(470, 450)
$install.Size = New-Object System.Drawing.Size(100, 30)
$form.Controls.Add($install)

$close = New-Object System.Windows.Forms.Button
$close.Text = 'Закрыть'
$close.Location = New-Object System.Drawing.Point(580, 450)
$close.Size = New-Object System.Drawing.Size(90, 30)
$form.Controls.Add($close)
$form.AcceptButton = $install

function Select-Folder([string]$title) {
    $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
    $dialog.Description = $title
    $dialog.ShowNewFolderButton = $true
    if ($dialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
        return $dialog.SelectedPath
    }
    return $null
}

$srcBrowse.Add_Click({
    $p = Select-Folder 'Папка Dark Sun (где лежат DSUN.EXE и GPLDATA.GFF)'
    if ($p) { $srcBox.Text = $p }
})
$dstBrowse.Add_Click({
    $p = Select-Folder 'Куда установить Dark Sun'
    if ($p) { $dstBox.Text = (Join-Path $p 'DarkSun-RU') }
})
$close.Add_Click({ $form.Close() })

$install.Add_Click({
    $src = $srcBox.Text.Trim()
    $dst = $dstBox.Text.Trim()
    if (-not (Test-Path -LiteralPath $src -PathType Container)) {
        [System.Windows.Forms.MessageBox]::Show('Папка игры не найдена.', 'Dark Sun', [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Warning) | Out-Null
        return
    }
    if (-not $dst) {
        [System.Windows.Forms.MessageBox]::Show('Укажите папку для установки.', 'Dark Sun', [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Warning) | Out-Null
        return
    }
    $py = Join-Path $root 'PYTHON\python.exe'
    if (-not (Test-Path -LiteralPath $py)) {
        [System.Windows.Forms.MessageBox]::Show('В комплекте нет PYTHON\python.exe.', 'Dark Sun', [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Error) | Out-Null
        return
    }

    $install.Enabled = $false
    $status.Text = 'Устанавливаю…'
    $log.Text = ''
    $form.Refresh()

    $outFile = [System.IO.Path]::GetTempFileName()
    $errFile = [System.IO.Path]::GetTempFileName()
    $arguments = @("`"$root\install.py`"", '--source', "`"$src`"", '--dest', "`"$dst`"")
    if (-not $dos.Checked) { $arguments += '--no-dosbox' }
    if (-not $ynt.Checked) { $arguments += '--no-yuanti' }

    $env:PYTHONUTF8 = '1'
    try {
        $p = Start-Process -FilePath $py -ArgumentList $arguments -Wait -PassThru -NoNewWindow `
            -RedirectStandardOutput $outFile -RedirectStandardError $errFile
        $text = ''
        if (Test-Path $outFile) { $text += (Get-Content -LiteralPath $outFile -Raw -Encoding UTF8) }
        if (Test-Path $errFile) { $text += (Get-Content -LiteralPath $errFile -Raw -Encoding UTF8) }
        $log.Text = $text.Trim()
        if ($p.ExitCode -eq 0) {
            $status.Text = 'Готово: ' + $dst
            [System.Windows.Forms.MessageBox]::Show("Установка завершена.`n`n$dst", 'Dark Sun', [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Information) | Out-Null
        } else {
            $status.Text = 'Ошибка установки — смотрите журнал ниже.'
            [System.Windows.Forms.MessageBox]::Show("Установка не завершена.`n`n$($log.Text)", 'Dark Sun', [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Error) | Out-Null
        }
    } catch {
        $status.Text = 'Ошибка: ' + $_.Exception.Message
        $log.Text = $_.Exception.ToString()
    } finally {
        Remove-Item -LiteralPath $outFile, $errFile -Force -ErrorAction SilentlyContinue
        $install.Enabled = $true
    }
})

[void]$form.ShowDialog()
