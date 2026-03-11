Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c uv run main.py", 0, False
