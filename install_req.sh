
#!/bin/bash

set -e

echo "=================================="
echo "     KALI MAC MANAGER INSTALLER"
echo "=================================="

if [ "$EUID" -ne 0 ]; then
    echo "[!] Please run with sudo:"
    echo "    sudo ./install_req.sh"
    exit 1
fi

echo "[+] Updating package lists..."
apt update

echo "[+] Installing system dependencies..."
apt install -y macchanger iproute2

echo
echo "[+] Checking dependencies..."

for cmd in python3 macchanger ip; do
    if command -v "$cmd" >/dev/null 2>&1; then
        echo "[OK] $cmd installed"
    else
        echo "[ERROR] $cmd is missing"
        exit 1
    fi
done

echo
echo "[SUCCESS] All dependencies installed!"
echo "Run the application using:"
echo "sudo python3 mac_manager.py"

