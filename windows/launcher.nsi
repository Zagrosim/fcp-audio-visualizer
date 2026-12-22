; Startprogramm: öffnet app.html in Microsoft Edge (oder Chrome) als eigenes App-Fenster ohne Adressleiste.
Unicode true
!include "LogicLib.nsh"
!include "WordFunc.nsh"

!define APPNAME "Audio Visualizer Studio"
!ifndef VERSION
  !define VERSION "2.5.0"
!endif

Name "${APPNAME}"
OutFile "build\AudioVisualizerStudio.exe"
Icon "app.ico"
SilentInstall silent
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=1031 "ProductName" "${APPNAME}"
VIAddVersionKey /LANG=1031 "FileDescription" "${APPNAME}"
VIAddVersionKey /LANG=1031 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=1031 "ProductVersion" "${VERSION}"
VIAddVersionKey /LANG=1031 "LegalCopyright" "MIT License"

Var BROWSER

!macro TRY P
  ${If} $BROWSER == ""
  ${AndIf} "${P}" != ""
    ${If} ${FileExists} "${P}"
      StrCpy $BROWSER "${P}"
    ${EndIf}
  ${EndIf}
!macroend

!macro TRYREG ROOT EXE
  ${If} $BROWSER == ""
    ReadRegStr $2 ${ROOT} "SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\${EXE}" ""
    ${WordReplace} "$2" '"' "" "+" $2
    !insertmacro TRY "$2"
  ${EndIf}
!macroend

Section
  StrCpy $0 "$EXEDIR\app.html"
  ${IfNot} ${FileExists} "$0"
    MessageBox MB_ICONSTOP "Die Datei app.html wurde nicht gefunden.$\r$\nBitte installiere ${APPNAME} neu."
    Quit
  ${EndIf}

  ; Pfad in eine file:///-Adresse umwandeln
  ${WordReplace} "$0" "%" "%25" "+" $1
  ${WordReplace} "$1" "\" "/" "+" $1
  ${WordReplace} "$1" " " "%20" "+" $1
  ${WordReplace} "$1" "#" "%23" "+" $1
  StrCpy $1 "file:///$1"

  StrCpy $BROWSER ""
  ; 1. Microsoft Edge (auf jedem Windows 10 und 11 vorhanden)
  !insertmacro TRYREG HKCU "msedge.exe"
  SetRegView 64
  !insertmacro TRYREG HKLM "msedge.exe"
  SetRegView 32
  !insertmacro TRYREG HKLM "msedge.exe"
  !insertmacro TRY "$PROGRAMFILES32\Microsoft\Edge\Application\msedge.exe"
  !insertmacro TRY "$PROGRAMFILES64\Microsoft\Edge\Application\msedge.exe"
  ; 2. Google Chrome
  !insertmacro TRYREG HKCU "chrome.exe"
  SetRegView 64
  !insertmacro TRYREG HKLM "chrome.exe"
  SetRegView 32
  !insertmacro TRYREG HKLM "chrome.exe"
  !insertmacro TRY "$LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
  !insertmacro TRY "$PROGRAMFILES64\Google\Chrome\Application\chrome.exe"
  !insertmacro TRY "$PROGRAMFILES32\Google\Chrome\Application\chrome.exe"

  ${If} $BROWSER != ""
    Exec '"$BROWSER" --app="$1" --window-size=1400,920'
  ${Else}
    ; 3. sonst im Standardbrowser öffnen
    ExecShell "open" "$0"
  ${EndIf}
SectionEnd
