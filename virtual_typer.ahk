; ==============================
; Virtual Typer with Standard Edit GUI + Slider
; ==============================
#NoEnv
SendMode Input
SetWorkingDir %A_ScriptDir%

; ------------------------------
; GUI Settings
; ------------------------------
Gui, Color, 20232a                     ; Dark background
Gui, Font, s10, Segoe UI               ; White font for labels

; ------------------------------
; Instructions Label
; ------------------------------
Gui, Add, Text, cWhite, Paste your text below:  

; ------------------------------
; Multi-line Edit Input Box (standard)
; ------------------------------
Gui, Add, Edit, vInputText w500 h200 +Wrap +WantTab,  ; Leave text color default (black)

; ------------------------------
; Typing Speed Slider
; ------------------------------
Gui, Add, Text, cWhite, Typing Speed (ms per character):
Gui, Add, Slider, vSpeedSlider w300 h30 Range1-200 TickInterval10, 50

; ------------------------------
; Buttons
; ------------------------------
Gui, Add, Button, gStartTyping w100, Start Typing  
Gui, Add, Button, gExitApp w100, Exit  

; ------------------------------
; Show GUI
; ------------------------------
Gui, Show, w550 h400, Virtual Typer
return

; ===============================
; StartTyping Button Action
; ===============================
StartTyping:
    Gui, Submit, NoHide  ; Save GUI input into variables
    TextToType := InputText  ; Get text from input box

    if (TextToType = "")  ; Check for empty input
    {
        MsgBox, 48, Error, Please paste some text first!
        return
    }

    TypingSpeed := SpeedSlider
    MsgBox, 64, Ready, Typing will start in 5 seconds. Click OK to begin.
    Sleep, 5000  ; 5-second delay

    ; Loop through each character in the text and type it
    Loop, Parse, TextToType
    {
        SendInput %A_LoopField%
        Sleep, TypingSpeed
    }

return

; ===============================
; Exit Button Action
; ===============================
ExitApp:
    ExitApp
return

; ===============================
; GUI Close
; ===============================
GuiClose:
    ExitApp
return
