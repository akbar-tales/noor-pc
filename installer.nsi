Name "Noor Assistant"
OutFile "Noor_Setup.exe"
InstallDir "$PROGRAMFILES\NoorAssistant"
RequestExecutionLevel admin
Page directory
Page instfiles
Section
  SetOutPath "$INSTDIR"
  File "dist\NoorAssistant.exe"
  CreateShortcut "$DESKTOP\Noor.lnk" "$INSTDIR\NoorAssistant.exe"
  CreateShortcut "$SMPROGRAMS\Noor.lnk" "$INSTDIR\NoorAssistant.exe"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd
Section "Uninstall"
  Delete "$INSTDIR\NoorAssistant.exe"
  Delete "$DESKTOP\Noor.lnk"
  Delete "$SMPROGRAMS\Noor.lnk"
  RMDir "$INSTDIR"
SectionEnd
