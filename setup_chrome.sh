#!/bin/bash

echo "========================================================================"
echo "  Chrome Remote Debugging Setup - Git Bash Windows"
echo "========================================================================"
echo ""

# 1. Kill Chrome existing
echo "🔴 Step 1: Kill Chrome existing..."
taskkill //F //IM chrome.exe 2>/dev/null
sleep 2
echo "✅ Done"
echo ""

# 2. Launch Chrome with port 9223
echo "🟢 Step 2: Launch Chrome with --remote-debugging-port=9223..."
echo ""

# Detect Chrome location (32-bit or 64-bit)
if [ -f "/c/Program Files/Google/Chrome/Application/chrome.exe" ]; then
  CHROME_PATH="/c/Program Files/Google/Chrome/Application/chrome.exe"
elif [ -f "/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" ]; then
  CHROME_PATH="/c/Program Files (x86)/Google/Chrome/Application/chrome.exe"
else
  echo "❌ Chrome not found!"
  echo "Please install Chrome or set path manually"
  exit 1
fi

echo "Chrome location: $CHROME_PATH"
echo ""

"$CHROME_PATH" \
  --remote-debugging-port=9223 \
  --user-data-dir="$HOME/chrome-debug" &

sleep 3
echo "✅ Chrome launched!"
echo ""

# 3. Check port 9223
echo "🔵 Step 3: Checking port 9223..."
echo ""

check_port() {
  netstat -ano 2>/dev/null | grep -i "9223.*LISTENING" > /dev/null
}

if check_port; then
  echo "✅ Port 9223 is LISTENING!"
  netstat -ano | grep 9223
else
  echo "⏳ Port not listening yet, waiting..."
  sleep 3
  
  if check_port; then
    echo "✅ Port 9223 is now LISTENING!"
    netstat -ano | grep 9223
  else
    echo "⚠️  Port 9223 still not listening"
    echo ""
    echo "Manual check:"
    echo "  netstat -ano | findstr 9223"
  fi
fi

echo ""
echo "========================================================================"
echo "  INSTRUKSI SELANJUTNYA:"
echo "========================================================================"
echo ""
echo "1. Di Chrome yang sudah terbuka:"
echo "   • Tab 1: Login Instagram (instagram.com)"
echo "   • Tab 2: Login PR.Social dashboard (pr.social/dashboard)"
echo ""
echo "2. Pastikan KEDUA akun sudah login dan aktif"
echo ""
echo "3. Di terminal baru, jalankan:"
echo "   python run_instagram_auto.py"
echo ""
echo "========================================================================"
