; NSIS installer for Dark Sun: Shattered Lands — Russian.
; Build with: makensis windows.nsi
; The payload/ folder must contain install.py, PYTHON/, patch/, engine/,
; DOSBOX/, SOUND-SB.CFG, SOUND-MIDI.CFG and VERSION.txt.

!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"

!define APP_NAME "Dark Sun: Shattered Lands — Russian"
!define APP_VERSION "0.99.1"
!define APP_EXE "DarkSunRU-Setup-${APP_VERSION}"

Name "${APP_NAME}"
OutFile "output\${APP_EXE}.exe"
InstallDir "$DOCUMENTS\Dark Sun RU"
InstallDirRegKey HKCU "Software\DarkSunRU" "InstallDir"
RequestExecutionLevel user
SetCompressor /SOLID lzma
ShowInstDetails show
ShowUninstDetails show

!define MUI_ICON "icons\DarkSunRU.ico"
!define MUI_UNICON "icons\DarkSunRU.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_NOAUTOCLOSE

Var SourceDir
Var SourceEdit
Var Flags
Var SelDosbox
Var SelYuant
Var SelDesktop

!insertmacro MUI_PAGE_WELCOME
Page custom SourcePageCreate SourcePageLeave
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "Russian"

Function .onInit
  ${GetParameters} $R0
  ${GetOptions} $R0 "/SOURCE=" $SourceDir
  ClearErrors
FunctionEnd

Function SourcePageCreate
  !insertmacro MUI_HEADER_TEXT "Папка игры" "Где установлена английская версия Dark Sun 1.10?"
  nsDialogs::Create 1018
  Pop $R0
  ${If} $R0 == error
    Abort
  ${EndIf}

  ${NSD_CreateLabel} 0 0 100% 24u "Выберите папку, в которой лежат DSUN.EXE, GPLDATA.GFF, RESOURCE.GFF, CINE.GFF и SEGOBJEX.GFF."
  Pop $R0
  ${NSD_CreateDirRequest} 0 32u 80% 12u "$SourceDir"
  Pop $SourceEdit
  ${NSD_CreateBrowseButton} 82% 32u 18% 12u "Обзор..."
  Pop $R0
  ${NSD_OnClick} $R0 SourceBrowse

  nsDialogs::Show
FunctionEnd

Function SourceBrowse
  nsDialogs::SelectFolderDialog "Папка игры Dark Sun" "$SourceDir"
  Pop $R0
  ${If} $R0 != error
    ${NSD_SetText} $SourceEdit "$R0"
  ${EndIf}
FunctionEnd

Function SourcePageLeave
  ${NSD_GetText} $SourceEdit $SourceDir
  ${IfNot} ${FileExists} "$SourceDir\DSUN.EXE"
    MessageBox MB_ICONEXCLAMATION "В выбранной папке нет DSUN.EXE."
    Abort
  ${EndIf}
  ${IfNot} ${FileExists} "$SourceDir\GPLDATA.GFF"
    MessageBox MB_ICONEXCLAMATION "В выбранной папке нет GPLDATA.GFF."
    Abort
  ${EndIf}
FunctionEnd

Section "DOSBox-версия" SecDosbox
SectionEnd

Section "yuan-ti" SecYuant
SectionEnd

Section /o "Ярлыки на рабочем столе" SecDesktop
SectionEnd

Section "-Install"
  SectionGetFlags ${SecDosbox} $SelDosbox
  SectionGetFlags ${SecYuant} $SelYuant
  SectionGetFlags ${SecDesktop} $SelDesktop
  IntOp $SelDosbox $SelDosbox & ${SF_SELECTED}
  IntOp $SelYuant $SelYuant & ${SF_SELECTED}
  IntOp $SelDesktop $SelDesktop & ${SF_SELECTED}

  ${If} $SelDosbox == 0
  ${AndIf} $SelYuant == 0
    IfSilent no_components
    MessageBox MB_ICONEXCLAMATION "Выберите хотя бы один вариант установки."
    Abort
    no_components:
    SetErrorLevel 3
    Quit
  ${EndIf}

  StrCpy $Flags ""
  ${If} $SelDosbox == 0
    StrCpy $Flags "$Flags --no-dosbox"
  ${EndIf}
  ${If} $SelYuant == 0
    StrCpy $Flags "$Flags --no-yuanti"
  ${EndIf}

  InitPluginsDir
  SetOutPath "$PLUGINSDIR"
  File /r "payload"

  CreateDirectory "$INSTDIR"
  SetOutPath "$INSTDIR"
  DetailPrint "Установка..."
  ExecWait '"$PLUGINSDIR\payload\PYTHON\python.exe" "$PLUGINSDIR\payload\install.py" --source "$SourceDir" --dest "$INSTDIR" --log "$INSTDIR\install.log" --no-launchers $Flags' $R0
  ${If} $R0 != 0
    IfSilent install_failed
    MessageBox MB_ICONSTOP "Установка не завершена. Подробности: $INSTDIR\install.log"
    Abort
    install_failed:
    SetErrorLevel 2
    Quit
  ${EndIf}

  SetOutPath "$INSTDIR\icons"
  File "icons\DarkSunRU.ico"
  File "icons\DarkSunYuanTi.ico"
  File "icons\DarkSunAdLib.ico"
  File "icons\DarkSunSoundFont.ico"

  SetOutPath "$INSTDIR"
  File "/oname=VERSION.txt" "payload\VERSION.txt"

  CreateDirectory "$SMPROGRAMS\Dark Sun RU"
  ${If} $SelYuant != 0
    SetOutPath "$INSTDIR"
    CreateShortCut "$SMPROGRAMS\Dark Sun RU\Dark Sun (yuan-ti).lnk" "$INSTDIR\YUANTI\DarkSunEngine.exe" "" "$INSTDIR\icons\DarkSunYuanTi.ico" 0
  ${EndIf}
  ${If} $SelDosbox != 0
    SetOutPath "$INSTDIR\GAME"
    CreateShortCut "$SMPROGRAMS\Dark Sun RU\Dark Sun (DOSBox, AdLib).lnk" "$INSTDIR\DOSBOX\dosbox.exe" '-conf "$INSTDIR\DOSBOX\dosbox-staging.conf" -c "mount c ." -c "c:" -c "copy SOUND-SB.CFG SOUND.CFG" -c "darksun.bat"' "$INSTDIR\icons\DarkSunAdLib.ico" 0
    CreateShortCut "$SMPROGRAMS\Dark Sun RU\Dark Sun (DOSBox, SoundFont).lnk" "$INSTDIR\DOSBOX\dosbox.exe" '-conf "$INSTDIR\DOSBOX\dosbox-midi.conf" -c "mount c ." -c "c:" -c "copy SOUND-MIDI.CFG SOUND.CFG" -c "darksun.bat"' "$INSTDIR\icons\DarkSunSoundFont.ico" 0
  ${EndIf}

  SetOutPath "$INSTDIR"
  CreateShortCut "$SMPROGRAMS\Dark Sun RU\Удалить Dark Sun.lnk" "$INSTDIR\uninstall.exe" "" "$INSTDIR\icons\DarkSunRU.ico" 0

  ${If} $SelDesktop != 0
    ${If} $SelYuant != 0
      SetOutPath "$INSTDIR"
      CreateShortCut "$DESKTOP\Dark Sun (yuan-ti).lnk" "$INSTDIR\YUANTI\DarkSunEngine.exe" "" "$INSTDIR\icons\DarkSunYuanTi.ico" 0
    ${EndIf}
    ${If} $SelDosbox != 0
      SetOutPath "$INSTDIR\GAME"
      CreateShortCut "$DESKTOP\Dark Sun (DOSBox, AdLib).lnk" "$INSTDIR\DOSBOX\dosbox.exe" '-conf "$INSTDIR\DOSBOX\dosbox-staging.conf" -c "mount c ." -c "c:" -c "copy SOUND-SB.CFG SOUND.CFG" -c "darksun.bat"' "$INSTDIR\icons\DarkSunAdLib.ico" 0
      CreateShortCut "$DESKTOP\Dark Sun (DOSBox, SoundFont).lnk" "$INSTDIR\DOSBOX\dosbox.exe" '-conf "$INSTDIR\DOSBOX\dosbox-midi.conf" -c "mount c ." -c "c:" -c "copy SOUND-MIDI.CFG SOUND.CFG" -c "darksun.bat"' "$INSTDIR\icons\DarkSunSoundFont.ico" 0
    ${EndIf}
  ${EndIf}

  WriteRegStr HKCU "Software\DarkSunRU" "InstallDir" "$INSTDIR"
  WriteUninstaller "$INSTDIR\uninstall.exe"

  DetailPrint "Готово: $INSTDIR"
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\Dark Sun RU\Dark Sun (yuan-ti).lnk"
  Delete "$SMPROGRAMS\Dark Sun RU\Dark Sun (DOSBox, AdLib).lnk"
  Delete "$SMPROGRAMS\Dark Sun RU\Dark Sun (DOSBox, SoundFont).lnk"
  Delete "$SMPROGRAMS\Dark Sun RU\Удалить Dark Sun.lnk"
  RMDir "$SMPROGRAMS\Dark Sun RU"

  Delete "$DESKTOP\Dark Sun (yuan-ti).lnk"
  Delete "$DESKTOP\Dark Sun (DOSBox, AdLib).lnk"
  Delete "$DESKTOP\Dark Sun (DOSBox, SoundFont).lnk"

  RMDir /r "$INSTDIR\GAME"
  RMDir /r "$INSTDIR\GAME-EN"
  RMDir /r "$INSTDIR\YUANTI"
  RMDir /r "$INSTDIR\DOSBOX"
  RMDir /r "$INSTDIR\icons"
  Delete "$INSTDIR\VERSION.txt"
  Delete "$INSTDIR\language.cfg"
  Delete "$INSTDIR\install.log"
  Delete "$INSTDIR\README-RU.txt"
  Delete "$INSTDIR\Запустить Dark Sun (yuan-ti).bat"
  Delete "$INSTDIR\Запустить Dark Sun (DOSBox).bat"
  Delete "$INSTDIR\Запустить Dark Sun (DOSBox, MIDI).bat"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"

  DeleteRegKey HKCU "Software\DarkSunRU"
SectionEnd
