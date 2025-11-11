# 📱 SQLMap Android Uygulaması - Kullanım Kılavuzu

## 📦 Proje İçeriği

Bu ZIP dosyası **tam bir Android projesi** içerir:

### ✅ Android Build Dosyaları
- `build.gradle` - Root level Gradle build script
- `app/build.gradle` - App level Gradle build script
- `settings.gradle` - Gradle settings
- `gradle.properties` - Gradle properties
- `gradlew`, `gradlew.bat` - Gradle wrapper scripts
- `gradle/wrapper/` - Gradle wrapper dosyaları
- `app/proguard-rules.pro` - ProGuard kuralları

### ✅ SQLMap (13 MB)
- `app/src/main/assets/sqlmap/` - Tam SQLMap kurulumu
- `app/src/main/assets/sqlmap/sqlmap.py` - Ana SQLMap script (26 KB)
- Tüm kütüphaneler (lib, plugins, data, extra, thirdparty)

### ✅ Python Kodları (İyileştirilmiş)
- `app/src/main/python/sqlmap_direct.py` - ✨ İyileştirilmiş Method 13
- `app/src/main/python/test_sqlmap_methods.py` - ✨ Düzeltilmiş Method 14
- `app/src/main/python/main.py` - Flask API
- `app/src/main/python/templates/` - HTML şablonları

### ✅ Android Kodları
- `app/src/main/java/uz/alien/easychaquopy/` - Kotlin/Java kodları
- `app/src/main/AndroidManifest.xml` - Manifest
- `app/src/main/res/` - Android resources

### 📄 Dokümantasyon
- `DEGISIKLIK_OZETI.md` - Yapılan değişiklikler
- `TEST_RAPORU.md` - Test senaryoları
- `NASIL_KULLANILIR.md` - Bu dosya

---

## 🚀 APK Oluşturma Adımları

### Yöntem 1: Android Studio (Önerilen)

1. **Projeyi Aç**
   ```
   - Android Studio'yu başlat
   - File -> Open
   - SQLMap-Android-v6-COMPLETE.zip'i çıkar
   - Çıkardığın klasörü seç
   ```

2. **Gradle Sync**
   ```
   - Android Studio otomatik Gradle sync başlatacak
   - "Sync Now" butonuna tıkla (gerekirse)
   - İndirmelerin bitmesini bekle (ilk sefer 5-10 dakika sürebilir)
   ```

3. **APK Oluştur**
   ```
   - Build -> Build Bundle(s) / APK(s) -> Build APK(s)
   - İşlem bitince "locate" linkine tıkla
   - APK dosyası: app/build/outputs/apk/debug/app-debug.apk
   ```

4. **APK'yı Yükle**
   ```
   - APK dosyasını Android cihazına kopyala
   - Dosya yöneticisinden APK'yı tıkla ve yükle
   - "Bilinmeyen kaynaklardan yükleme" izni gerekebilir
   ```

### Yöntem 2: Komut Satırı

```bash
# Projeyi çıkar
unzip SQLMap-Android-v6-COMPLETE.zip -d SQLMapProject
cd SQLMapProject

# Gradle wrapper ile build
./gradlew assembleDebug

# APK yolu
# app/build/outputs/apk/debug/app-debug.apk
```

---

## 🧪 Test Adımları

### 1. İlk Başlatma

1. **Uygulamayı Aç**
   - SQLMap Chaquopy uygulamasını başlat
   - İlk açılışta izinler istenebilir (İzin ver)

2. **Test Menüsüne Git**
   - Ana ekranda "Test Menu" butonuna tıkla
   - Test sayfası yüklenecek

### 2. Sistem Kontrolü (Önemli!)

1. **Diagnostics Paneli**
   - Test menüsünde "System Diagnostics" butonuna tıkla
   - Şunları kontrol et:

   ```
   ✅ Python Version: 3.8.x
   ✅ Chaquopy Status: OK
   ✅ SQLMap Status: Found
   ✅ SQLMap Size: ~13 MB
   ✅ SQLMap Location: /data/data/.../files/sqlmap/
   ```

2. **Eğer SQLMap Size küçükse** (< 10 MB):
   - Uygulamayı kapat
   - Önbelleği temizle (Settings -> Apps -> SQLMap -> Clear Cache)
   - Uygulamayı tekrar aç
   - Bekle (SQLMap assets'ten kopyalanıyor - 1-2 dakika)

### 3. SQLMap Testleri

#### Test URL
```
http://testphp.vulnweb.com/artists.php?artist=1
```

#### Test Önceliği

**1. Method 13 (Direct Import)** - EN ÖNEMLİ ⭐
- "Test Method 13" butonuna tıkla
- Beklenen süre: 30-60 saniye
- Beklenen sonuç: ✅ SUCCESS
- Log'da sqlmap banner'ı görünmeli

**2. Method 14 (Portable Launcher)** - İKİNCİ ÖNCELİK ⭐
- "Test Method 14" butonuna tıkla
- Beklenen süre: 30-60 saniye
- Beklenen sonuç: ✅ SUCCESS
- Log'da sqlmap banner'ı görünmeli

**3. Method 9 (Simple SQL Test)** - DOĞRULAMA
- Sadece Python'un çalıştığını doğrular
- SQLMap çalıştırmaz, basit bir test

### 4. Sonuç Analizi

#### ✅ BAŞARILI Senaryo:

```
Method 13 veya Method 14:
---------------------------
Status: SUCCESS
Output: 
  [*] starting @ 13:45:32 /2025-11-11/
  [*] testing connection to the target URL
  [*] testing if the target URL content is stable
  ...
  [*] testing 'MySQL >= 5.0 AND error-based'
  ...
```

#### ❌ BAŞARISIZ Senaryo:

```
Method 13:
----------
Status: FAILED
Error: argument -C/--columns: conflicting option string
```
veya
```
Method 14:
----------
Status: ERROR
Error: [Farklı bir hata mesajı]
```

---

## 📊 Sonuç Raporu Şablonu

Lütfen test sonuçlarını şu formatta paylaşın:

```
**APK Bilgileri:**
- APK Oluşturuldu: ✅ / ❌
- Uygulama Açıldı: ✅ / ❌
- Test Menüsü Açıldı: ✅ / ❌

**System Diagnostics:**
- Python Version: [3.8.x]
- SQLMap Status: ✅ Found / ❌ Not Found
- SQLMap Size: [13 MB / X MB]
- SQLMap Location: [path]

**Method 13 (Direct Import):**
- Status: [SUCCESS / FAILED / ERROR]
- Execution Time: [X saniye]
- Error (varsa): [hata mesajı]
- Output (ilk 20 satır): 
  [log çıktısı]

**Method 14 (Portable Launcher):**
- Status: [SUCCESS / FAILED / ERROR]
- Execution Time: [X saniye]
- Error (varsa): [hata mesajı]
- Output (ilk 20 satır):
  [log çıktısı]
```

---

## 🔧 Sorun Giderme

### Sorun 1: Gradle Sync Hatası
**Çözüm:**
- Android Studio'da: File -> Invalidate Caches -> Invalidate and Restart
- Gradle wrapper'ı yeniden indir

### Sorun 2: SQLMap Bulunamadı (Not Found)
**Çözüm:**
- Uygulamayı kapat ve önbelleği temizle
- Uygulamayı tekrar aç ve 2 dakika bekle
- Diagnostics'i tekrar kontrol et

### Sorun 3: Build Hatası (Chaquopy)
**Çözüm:**
- `app/build.gradle` dosyasında Chaquopy version'u kontrol et
- Internet bağlantısını kontrol et (Gradle indirmeler yapıyor)

### Sorun 4: APK Yüklenmiyor
**Çözüm:**
- Settings -> Security -> "Unknown sources" aktif et
- Eğer önceki bir sürüm yüklüyse önce kaldır

### Sorun 5: Method 13 ve 14 İkisi de Başarısız
**Rapor Edin:**
- Tam hata mesajlarını
- Log çıktılarını
- System diagnostics bilgilerini
- Screenshots (varsa)

---

## 📞 İletişim

Test sonuçlarınızı yukarıdaki şablon formatında paylaşın. Özellikle:

1. **SQLMap Size'ı mutlaka kontrol edin** (13 MB olmalı)
2. **Method 13'ü ilk önce test edin**
3. **Tam log çıktılarını paylaşın**
4. **Hata ekran görüntüleri ekleyin**

---

## 🎯 Beklentiler

Bu düzeltmelerle:
- ✅ SQLMap tam olarak yüklenmeli (13 MB)
- ✅ Method 13 veya Method 14'ten en az biri çalışmalı
- ✅ Gerçek SQLMap taraması yapılabilmeli
- ✅ Sonuçlar log'da görünmeli

**Başarılar! 🚀**
