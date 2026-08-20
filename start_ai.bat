@echo off

echo ========================================
echo     AI Document Assistant
echo ========================================
echo.

echo Starting Qwen AI server...
start "Qwen AI Server" cmd /k ""C:\Users\USER\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama.exe" serve -m "C:\Users\USER\.cache\huggingface\hub\models--Qwen--Qwen2.5-1.5B-Instruct-GGUF\snapshots\91cad51170dc346986eccefdc2dd33a9da36ead9\qwen2.5-1.5b-instruct-q4_k_m.gguf""

timeout /t 5 /nobreak >nul

echo Starting Streamlit...
start "AI Document Assistant" cmd /k "cd /d C:\Users\USER\Desktop\Manohar\AI_File_ChatBot && call venv\Scripts\activate && streamlit run app.py"

echo.
echo ========================================
echo   AI Document Assistant is starting...
echo ========================================
echo.
echo Keep both windows open while using it.
pause