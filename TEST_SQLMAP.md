# 🧪 SQLMap Android - Test Rehberi

## Hızlı Test

### 1. APK Kur ve Başlat
```bash
adb install app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n uz.alien.easychaquopy/.activity.MainActivity
```

### 2. Logları İzle
```bash
adb logcat | grep -E "(SQLMap|Flask|Python)"
```

**Beklenen çıktı:**
```
✅ SQLMap ready at: /data/data/.../files/sqlmap/sqlmap.py
✅ Flask sunucusu başlatılıyor...
✅ Hazır!
```

---

## Detaylı Test Adımları

### Test 1: SQLMap Kurulum Kontrolü

**Uygulama içinde:**
1. Ayarlar/Settings bölümüne git
2. "Check SQLMap Status" tıkla

**Beklenen sonuçlar:**
- ✅ **İlk çalışma:** "SQLMap indiriliyor..." → "Kuruldu!"
- ✅ **Sonraki çalışmalar:** "SQLMap hazır!"

**Logcat kontrolü:**
```bash
adb logcat | grep SQLMap

# Beklenen:
# ✅ SQLMap found at: ...
# ✅ SQLMap installed at: ...
```

---

### Test 2: Basit Tarama

**Test URL'si:**
```
http://testphp.vulnweb.com/artists.php?artist=1
```

**Adımlar:**
1. Ana ekranda hedef URL'yi gir
2. "SQLMap Taraması Başlat" tıkla
3. İlerleme çubuğunu izle

**Beklenen sonuçlar:**
- ✅ İlerleme %0 → %100
- ✅ Veritabanları listeleniyor
- ✅ DBMS türü gösteriliyor (MySQL)
- ✅ **"sqlmap: not found" hatası YOK!**

**Logcat kontrolü:**
```bash
adb logcat | grep -A 5 "Executing SQLMap"

# Beklenen:
# 🚀 Executing SQLMap...
# 🤖 Android command: python /data/.../sqlmap.py -u http://... --batch --dbs
```

---

### Test 3: Hata Durumları

#### Durum 1: İnternet Bağlantısı Yok
**Beklenen:**
```
⚠️ SQLMap indirilemedi. İnternet bağlantınızı kontrol edin.
```

#### Durum 2: SQLMap İndirilemiyor
**Çözüm:**
1. Uygulamayı tamamen kapat
2. Uygulama verilerini temizle:
   ```bash
   adb shell pm clear uz.alien.easychaquopy
   ```
3. Yeniden başlat

#### Durum 3: Tarama Başlamıyor
**Logcat kontrolü:**
```bash
adb logcat *:E | grep -i error

# Hata mesajlarını kontrol et
```

---

## Otomatik Test Scripti

### test_sqlmap.sh
```bash
#!/bin/bash

echo "🧪 SQLMap Android Test Başlıyor..."

# APK kur
echo "📱 APK kuruluyor..."
adb install -r app/build/outputs/apk/debug/app-debug.apk

# Uygulamayı başlat
echo "🚀 Uygulama başlatılıyor..."
adb shell am start -n uz.alien.easychaquopy/.activity.MainActivity

# 5 saniye bekle
echo "⏳ SQLMap kontrolü için bekleniyor..."
sleep 5

# Logları kontrol et
echo "📋 Log kontrolü:"
adb logcat -d | grep -i sqlmap | tail -10

# Başarı kontrolü
if adb logcat -d | grep -q "SQLMap ready"; then
    echo "✅ TEST BAŞARILI! SQLMap hazır."
    exit 0
else
    echo "❌ TEST BAŞARISIZ! SQLMap hazır değil."
    echo "Log detayları:"
    adb logcat -d | grep -E "(ERROR|Exception)" | tail -5
    exit 1
fi
```

**Kullanım:**
```bash
chmod +x test_sqlmap.sh
./test_sqlmap.sh
```

---

## Debug Kontrol Listesi

### ✅ APK Build
- [ ] Build başarılı (`BUILD SUCCESSFUL`)
- [ ] APK oluştu (`app/build/outputs/apk/debug/app-debug.apk`)
- [ ] APK boyutu ~80-100MB

### ✅ Kurulum
- [ ] APK cihaza kuruldu
- [ ] Uygulama açılıyor
- [ ] İzinler verildi (Storage, Network)

### ✅ SQLMap Durumu
- [ ] SQLMap otomatik indiriliyor
- [ ] `sqlmap.py` dosyası var
- [ ] Logda "SQLMap ready" görünüyor

### ✅ Tarama
- [ ] URL girildi
- [ ] Tarama başladı
- [ ] İlerleme gösteriliyor
- [ ] Veritabanları listeleniyor
- [ ] **Hata YOK!**

---

## Sorun Giderme

### Problem: "sqlmap: not found" HALA görünüyor

**Çözüm 1: Cache temizle**
```bash
adb shell pm clear uz.alien.easychaquopy
```

**Çözüm 2: APK'yı tamamen kaldır**
```bash
adb uninstall uz.alien.easychaquopy
./gradlew clean
./gradlew assembleDebug
adb install app/build/outputs/apk/debug/app-debug.apk
```

**Çözüm 3: SQLMap yolunu kontrol et**
```bash
adb logcat | grep "SQLMap"

# Beklenen yol:
# /data/data/uz.alien.easychaquopy/files/sqlmap/sqlmap.py
```

### Problem: SQLMap indirilmiyor

**Kontrol:**
```bash
# İnternet bağlantısı
adb shell ping -c 3 github.com

# Uygulama izinleri
adb shell dumpsys package uz.alien.easychaquopy | grep permission

# Storage erişimi
adb shell ls -la /data/data/uz.alien.easychaquopy/files/
```

---

## Başarı Kriterleri

### ✅ Minimum Gereksinimler
1. APK build oluyor
2. Uygulama açılıyor
3. SQLMap indiriliyor
4. **"sqlmap: not found" hatası YOK**
5. Test URL ile tarama çalışıyor

### 🎯 Tam Başarı
1. Tüm minimum gereksinimler ✅
2. Veritabanları listeleniyor
3. Tablolar gösteriliyor
4. Sütunlar gösteriliyor
5. Veri dökümü çalışıyor
6. Sonuçlar indiriliyor

---

## Test Sonuçları Paylaşma

Sorun yaşıyorsanız şu bilgileri paylaşın:

```bash
# 1. Android sürümü
adb shell getprop ro.build.version.release

# 2. Uygulama logları
adb logcat -d > app_logs.txt

# 3. SQLMap durumu
adb shell ls -la /data/data/uz.alien.easychaquopy/files/sqlmap/

# 4. Build çıktısı
./gradlew assembleDebug > build_log.txt 2>&1
```

---

**Not:** İlk çalıştırmada SQLMap indirme 1-2 dakika sürebilir. Sabırlı olun! 🚀
