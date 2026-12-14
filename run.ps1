# CareerLens AI — launcher script
# Run this from the project root: .\run.ps1

$streamlit = "C:\Users\pkeer\AppData\Roaming\Python\Python313\Scripts\streamlit.exe"

if (-not (Test-Path $streamlit)) {
    # Fallback: try python -m streamlit
    Write-Host "streamlit.exe not found at expected location, trying python -m streamlit..."
    python -m streamlit run app.py
} else {
    Write-Host "Starting CareerLens AI at http://localhost:8501"
    & $streamlit run app.py
}
