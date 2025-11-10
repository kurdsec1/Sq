# 🚀 SQLMap Android - Kurulum Rehberi

## ⚠️ Önemli Notlar

Bu uygulama **Android Studio** veya **Android IDE** gibi tam özellikli bir IDE gerektirir.

### İzin Hataları için Çözümler

Eğer şu hatayı alıyorsanız:
```
Error: [Errno 13] Permission denied: 'lib' -> '/storage/emulated/0/.../lib64'
```

**Çözüm 1: Proje Konumunu Değiştirin**
```
1. Projeyi internal storage yerine cihaz hafızasına taşıyın
2. Yol: /sdcard/ yerine /data/local/tmp/ kullanın
```

**Çözüm 2: Build Klasörünü Temizleyin**
```bash
# Android Studio'da:
Build → Clean Project
Build → Rebuild Project
```

**Çözüm 3: Gradle Cache Temizle**
```bash
# Terminal'de proje dizininde:
./gradlew clean
./gradlew cleanBuildCache
```

**Çözüm 4: Android IDE'de İzinler**
```
1. Ayarlar → Uygulamalar → Android IDE
2. İzinler → Storage → İzin Ver
3. Uygulamayı yeniden başlat
```

## 📋 Gerekli Yazılımlar

### Android Studio (Önerilen)
- **İndirme:** https://developer.android.com/studio
- **Minimum Sürüm:** Arctic Fox (2020.3.1) veya üzeri
- **RAM:** En az 8GB (16GB önerilir)
- **Disk:** En az 10GB boş alan

### Android IDE (Mobile)
- **İndirme:** Google Play Store
- **Not:** İzin sorunları yaşanabilir
- **Öneri:** Projeyi `/data/local/tmp/` klasöründe açın

## 🛠️ Adım Adım Kurulum

### 1. Projeyi İndirin
```
ZIP dosyasını indirin ve çıkartın
```

### 2. Android Studio'da Açın
```
File → Open
SQLMap klasörünü seçin
```

### 3. Gradle Sync
```
Otomatik başlamalı, yoksa:
File → Sync Project with Gradle Files
```

### 4. Python Runtime İndirilecek
```
İlk sync sırasında:
- Python 3.8 runtime (~50MB)
- Flask 2.3.0
- Requests 2.31.0
otomatik indirilir (2-3 dakika)
```

### 5. Build
```
Build → Make Project
veya
Ctrl+F9 (Windows/Linux)
Cmd+F9 (Mac)
```

### 6. APK Oluştur
```
Build → Build Bundle(s) / APK(s) → Build APK(s)
APK konumu: app/build/outputs/apk/debug/app-debug.apk
```

## 🐛 Build Hataları ve Çözümler

### Hata: "Cannot resolve symbol"
**Çözüm:**
```
File → Invalidate Caches / Restart
```

### Hata: "Gradle build failed"
**Çözüm:**
```bash
./gradlew clean build --refresh-dependencies
```

### Hata: "Python version not found"
**Çözüm:**
```
build.gradle dosyasında:
python {
    version "3.8"  // Bu satırı kontrol edin
}
```

### Hata: "Out of memory"
**Çözüm:**
```
gradle.properties dosyasına ekleyin:
org.gradle.jvmargs=-Xmx4096m -Dfile.encoding=UTF-8
```

## 📱 APK Kurulumu

### 1. APK Dosyasını Cihaza Aktar
```
adb install app/build/outputs/apk/debug/app-debug.apk
```

veya

```
APK dosyasını telefona kopyalayın
Dosya yöneticisinden açıp kurun
```

### 2. Güvenlik Ayarları
```
Ayarlar → Güvenlik → Bilinmeyen Kaynaklar → İzin Ver
```

### 3. İlk Çalıştırma
```
1. Uygulamayı açın
2. İzinleri kabul edin
3. SQLMap otomatik indirilecek (~20MB, 1-2 dk)
4. Flask sunucusu başlayacak
5. Hazır!
```

## 🔍 Test Etme

### Uygulama İçi Test
```
1. Hedef URL: http://testphp.vulnweb.com/artists.php?artist=1
2. "SQLMap Taraması Başlat" tıklayın
3. Sonuçları bekleyin
```

### Logcat İzleme
```
Android Studio → Logcat
Filter: "SQLMap" veya "Flask"
```

## 💡 İpuçları

### Build Süresini Azaltma
```gradle
// build.gradle'a ekleyin:
android {
    buildTypes {
        debug {
            minifyEnabled false
            shrinkResources false
        }
    }
}
```

### Sadece ARM64 için Build
```gradle
ndk {
    abiFilters "arm64-v8a"  // Sadece ARM64
}
```

### Offline Build
```
İlk build'den sonra:
File → Settings → Gradle → Offline mode (✓)
```

## 📞 Destek

### Sorun mu yaşıyorsunuz?

**1. Logları Kontrol Edin:**
```
Android Studio → Build → Build Output
Android Studio → Logcat
```

**2. Gradle Output:**
```
View → Tool Windows → Build
```

**3. Python Logs:**
```
Uygulama içinde: Ayarlar → Logs
```

### Sık Sorulan Sorular

**S: Build çok uzun sürüyor**
C: İlk build 5-10 dakika sürebilir. Python runtime indirilir.

**S: SQLMap çalışmıyor**
C: İnternet bağlantınızı kontrol edin. SQLMap GitHub'dan indirilir.

**S: "No Python found" hatası**
C: Chaquopy Python runtime otomatik indirilir, bekleyin.

**S: APK boyutu çok büyük**
C: Python runtime dahil, normal boyut ~80-100MB

## 🎯 Başarılı Build Kontrolü

Build başarılıysa göreceksiniz:
```
BUILD SUCCESSFUL in 5m 23s
142 actionable tasks: 142 executed
```

APK konumu:
```
app/build/outputs/apk/debug/app-debug.apk
```

## ⚡ Hızlı Başlangıç

```bash
# 1. Proje dizinine gidin
cd SQLMap/

# 2. Temizlik
./gradlew clean

# 3. Build
./gradlew assembleDebug

# 4. Kurulum
adb install app/build/outputs/apk/debug/app-debug.apk

# 5. Başlat
adb shell am start -n uz.alien.easychaquopy/.MainActivity
```

## 📖 Ek Kaynaklar

- [Chaquopy Docs](https://chaquo.com/chaquopy/doc/current/)
- [SQLMap GitHub](https://github.com/sqlmapproject/sqlmap)
- [Android Developer Guide](https://developer.android.com/guide)

---

**Not:** İlk build ve çalıştırma toplamda ~10 dakika sürebilir. Sabırlı olun!
