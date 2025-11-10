#!/bin/bash

# SQLMap Android - Build Script için Python Kurulumu

echo "🔧 Android IDE için Python Kontrolü..."

# Python kontrolü
if command -v python3 &> /dev/null; then
    PYTHON_PATH=$(which python3)
    echo "✅ Python bulundu: $PYTHON_PATH"
    echo "Python versiyonu: $(python3 --version)"
else
    echo "❌ Python bulunamadı!"
    echo ""
    echo "📱 Android IDE Kullanıyorsanız:"
    echo "1. Termux kurun: https://f-droid.org/en/packages/com.termux/"
    echo "2. Termux'ta: pkg install python"
    echo "3. Python yolunu build.gradle'a ekleyin:"
    echo "   python {"
    echo "       buildPython '/data/data/com.termux/files/usr/bin/python3'"
    echo "   }"
    echo ""
    echo "💻 Android Studio Kullanıyorsanız:"
    echo "Python yüklü değilse:"
    echo "- Windows: https://www.python.org/downloads/"
    echo "- Mac: brew install python3"
    echo "- Linux: sudo apt install python3"
    exit 1
fi

# Pip kontrolü
if python3 -m pip --version &> /dev/null; then
    echo "✅ Pip bulundu"
else
    echo "⚠️  Pip bulunamadı, kuruluyor..."
    python3 -m ensurepip --default-pip
fi

# Gerekli paketleri kontrol et
echo ""
echo "📦 Gerekli Python paketleri kontrol ediliyor..."

REQUIRED_PACKAGES=("flask" "requests")
MISSING_PACKAGES=()

for package in "${REQUIRED_PACKAGES[@]}"; do
    if python3 -c "import $package" 2>/dev/null; then
        echo "✅ $package kurulu"
    else
        echo "❌ $package eksik"
        MISSING_PACKAGES+=($package)
    fi
done

if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo ""
    echo "⚠️  Eksik paketler bulundu. Chaquopy build sırasında otomatik yüklenecek."
    echo "Eksik: ${MISSING_PACKAGES[@]}"
fi

echo ""
echo "✅ Hazır! Şimdi build yapabilirsiniz:"
echo "./gradlew assembleDebug"
