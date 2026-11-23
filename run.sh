#!/usr/bin/env bash
# SentinelSpread Helper Script
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_PY="$SCRIPT_DIR/.venv/bin/python"
VENV_PYTEST="$SCRIPT_DIR/.venv/bin/pytest"
VENV_UVICORN="$SCRIPT_DIR/.venv/bin/uvicorn"

if [ ! -f "$VENV_PY" ]; then
    echo "Virtual environment not found! Please run: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r stego_crypto_api/requirements.txt"
    exit 1
fi

case "$1" in
    start|server)
        echo "=========================================================="
        echo "  Starting SentinelSpread Web App & Workbench on Port 8001"
        echo "  Open in Browser: http://localhost:8001"
        echo "=========================================================="
        "$VENV_UVICORN" app:app --host 127.0.0.1 --port 8001 --reload
        ;;
    test)
        echo "=========================================================="
        echo "  Running SentinelSpread Pipeline & Web API Test Suites"
        echo "=========================================================="
        echo "[*] Running core pipeline tests..."
        "$VENV_PYTEST" tests
        echo ""
        echo "[*] Running Web API tests..."
        PYTHONPATH=".venv:stego_crypto_api:." "$VENV_PYTEST" stego_crypto_api
        ;;
    demo-audio)
        echo "=========================================================="
        echo "  Demonstrating DSSS Audio Covert Communication (-8 dB SNR)"
        echo "=========================================================="
        "$VENV_PY" listen_to_signal.py --text "Top Secret Message: SentinelSpread Link Established!"
        echo ""
        echo "[+] WAV files generated in: listen_out/"
        echo "    1_narrowband.wav   -> Clean unspread signal"
        echo "    2_spread_sf16.wav  -> DSSS spread signal (broadband hiss)"
        echo "    3_spread_noisy.wav -> Spread + Heavy AWGN noise (decodes 100%)"
        ;;
    demo-plots)
        echo "=========================================================="
        echo "  Generating BER vs SNR & PSD Flattening Plots"
        echo "=========================================================="
        mkdir -p eval
        "$VENV_PY" cli.py plot-ber
        "$VENV_PY" cli.py plot-psd
        echo "[+] Plots saved in eval/ directory (ber_vs_snr.png, psd_flattening.png)"
        ;;
    demo-gain)
        echo "=========================================================="
        echo "  Benchmarking Empirical Processing Gain (Gp)"
        echo "=========================================================="
        "$VENV_PY" cli.py benchmark-gain
        ;;
    demo-detect)
        echo "=========================================================="
        echo "  Running Stage 5 Detector & FHSS Hardening Sweep"
        echo "=========================================================="
        "$VENV_PY" cli.py detect-sweep
        echo ""
        echo "[*] Running with Frequency-Hopping Spread Spectrum (FHSS):"
        "$VENV_PY" cli.py detect-sweep --fhss
        ;;
    demo-crypto)
        echo "=========================================================="
        echo "  Testing AES-256-GCM + RSA-2048-OAEP Round-Trip"
        echo "=========================================================="
        mkdir -p keys eval
        "$VENV_PY" cli.py encrypt -i "Review Demo: Confidential Project Data" --type text -o eval/bundle.bin --save-keys
        "$VENV_PY" cli.py decrypt -i eval/bundle.bin -k keys/private_key.pem -o eval/recovered.txt
        echo "[+] Recovered text:"
        cat eval/recovered.txt
        echo ""
        ;;
    pdf)
        echo "=========================================================="
        echo "  Compiling Project Master Guide to PDF"
        echo "=========================================================="
        "$VENV_PY" generate_pdf.py
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" --headless --disable-gpu --run-all-compositor-stages-before-draw --virtual-time-budget=6000 --allow-file-access-from-files --print-to-pdf="SENTINELSPREAD_COMPLETE_PROJECT_GUIDE.pdf" "file://$SCRIPT_DIR/stego_crypto_frontend/project_guide.html"
        echo "[+] PDF compiled successfully: SENTINELSPREAD_COMPLETE_PROJECT_GUIDE.pdf"
        ;;
    *)
        echo "SentinelSpread Quick Runner"
        echo "Usage: ./run.sh [command]"
        echo ""
        echo "Commands:"
        echo "  start        - Launch the web app & interactive workbench (http://localhost:8001)"
        echo "  test         - Run all pipeline and API unit tests"
        echo "  pdf          - Compile the 12-page comprehensive master guide into a PDF"
        echo "  demo-audio   - Run listen_to_signal.py (-8 dB covert audio recovery)"
        echo "  demo-plots   - Generate BER waterfall and PSD spectral flattening plots"
        echo "  demo-gain    - Verify processing gain across spreading factors (16, 32, 64, 128)"
        echo "  demo-detect  - Run detector sweep (Energy, Flatness, Kurtosis, Autocorr, ML)"
        echo "  demo-crypto  - Run AES-256-GCM + RSA encryption/decryption round-trip"
        ;;
esac
