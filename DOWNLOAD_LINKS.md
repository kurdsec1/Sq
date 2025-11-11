# 📦 SQLMap Test Menu - İndirme Linkleri

## 🔗 İndirme Bağlantıları

### Yöntem 1: Web Arayüzünden İndirme (Tavsiye Edilen)

1. Flask sunucusunu başlatın
2. Tarayıcıdan açın: **http://localhost:5000/download**
3. "İndir" butonuna tıklayın

### Yöntem 2: Doğrudan API Endpoint

```bash
curl -O http://localhost:5000/download_zip
```

veya tarayıcıdan:
```
http://localhost:5000/download_zip
```

### Yöntem 3: Manuel Dosya İndirme

Dosya konumu:
```
/app/SQLMap-Test-Menu-v3.zip
```

Kopyalamak için:
```bash
cp /app/SQLMap-Test-Menu-v3.zip ~/Desktop/
```

## 📊 Dosya Bilgileri

- **Dosya Adı:** SQLMap-Test-Menu-v3.zip
- **Boyut:** ~800 KB
- **Format:** ZIP Archive
- **İçerik:** Tüm proje dosyaları (node_modules hariç)

## 📁 Zip İçeriği

```
SQLMap-Test-Menu-v3.zip
├── app/
│   └── src/
│       └── main/
│           ├── python/
│           │   ├── main.py (güncellenmiş)
│           │   ├── test_sqlmap_methods.py (YENİ)
│           │   ├── sqlmap_wrapper.py
│           │   ├── sqlmap_api.py
│           │   ├── github_manager.py
│           │   └── templates/
│           │       ├── test_menu.html (YENİ)
│           │       └── download.html (YENİ)
│           ├── java/
│           └── res/
├── backend/
│   ├── server.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── test_backend.py (YENİ)
├── TEST_MENU_TR.md (YENİ)
├── DOWNLOAD_LINKS.md (bu dosya)
├── README_TR.md
├── DUZELTME_NOTLARI.md
├── build.gradle
├── settings.gradle
└── gradlew

```

## 🚀 Kurulum Adımları

### 1. Zip Dosyasını İndirin

Yukarıdaki yöntemlerden birini kullanarak zip dosyasını indirin.

### 2. Dosyayı Çıkartın

```bash
unzip SQLMap-Test-Menu-v3.zip -d SQLMap-Test-Menu
cd SQLMap-Test-Menu
```

### 3. Android Studio'da Açın

1. Android Studio'yu açın
2. "Open an Existing Project" seçin
3. Çıkarttığınız klasörü seçin

### 4. Gradle Sync

```
Tools → Android → Sync Project with Gradle Files
```

### 5. Build ve Çalıştır

```
Build → Make Project
Run → Run 'app'
```

## 🧪 Test Menüsünü Kullanın

### Web Arayüzü

Uygulama çalıştıktan sonra tarayıcıdan:
```
http://localhost:5000/test
```

### Test Başlatma

1. Test URL'sini girin (varsayılan: testphp.vulnweb.com)
2. "Testleri Başlat" butonuna tıklayın
3. 1-2 dakika bekleyin
4. Sonuçları görüntüleyin

### Test Scripti

```bash
cd SQLMap-Test-Menu
python test_backend.py
```

## 📱 Android'de Kullanım

### API Endpoints

#### Test Başlatma
```
POST http://localhost:5000/test_methods
Body: test_url=http://testphp.vulnweb.com/artists.php?artist=1
```

#### Sonuçları Alma
```
GET http://localhost:5000/test_results
```

#### Belirli Yöntemle Tarama
```
POST http://localhost:5000/run_sqlmap_with_method
Body:
  - target_url: hedef URL
  - method_id: method_1
  - additional_params: --level=3
```

## 🔍 Sorun Giderme

### ZIP İndirilemiyorsa

**Çözüm 1:** Flask sunucusunun çalıştığından emin olun
```bash
curl http://localhost:5000/check_sqlmap
```

**Çözüm 2:** Dosyayı manuel olarak kopyalayın
```bash
cp /app/SQLMap-Test-Menu-v3.zip /path/to/destination/
```

**Çözüm 3:** Başka bir port deneyin
```python
# main.py'de
app.run(host='0.0.0.0', port=8080, debug=True)
```

### Sunucu Başlatılamıyorsa

```bash
cd /app/app/src/main/python
python3 main.py
```

Hata mesajını kontrol edin ve gerekli paketleri yükleyin:
```bash
pip install flask requests
```

## 📞 Destek

Sorun yaşarsanız:

1. **Logları kontrol edin:**
   ```bash
   adb logcat | grep -E "(SQLMap|Flask|Python)"
   ```

2. **Test scriptini çalıştırın:**
   ```bash
   python test_backend.py
   ```

3. **Dokümantasyona bakın:**
   - TEST_MENU_TR.md - Detaylı kullanım kılavuzu
   - README_TR.md - Genel bilgiler
   - DUZELTME_NOTLARI.md - Yapılan düzeltmeler

## 📝 Versiyon Notları

### v3.0 (11 Kasım 2025)

#### Yeni Özellikler
- ✅ Test Modülü - 6 farklı yöntemle SQLMap testi
- ✅ Web Test Arayüzü - Modern ve kullanıcı dostu
- ✅ Geliştirilmiş Hata Yönetimi - Detaylı logging
- ✅ Backend Test Scripti - Otomatik test
- ✅ Yeni API Endpoints - Android entegrasyonu
- ✅ İndirme Sayfası - Kolay erişim

#### Düzeltmeler
- ✅ INTERNAL SERVER ERROR hatası giderildi
- ✅ subprocess çalıştırma iyileştirildi
- ✅ Log çıktıları geliştirildi
- ✅ Hata mesajları daha açıklayıcı

#### Bilinen Sorunlar
- İlk test 1-2 dakika sürebilir
- İnternet bağlantısı gereklidir
- SQLMap'in indirilmesi gerekebilir

## 🎉 Sonuç

Artık SQLMap Test Menüsü ile uygulamanızda hangi yöntemin çalıştığını test edebilir ve INTERNAL SERVER ERROR hatalarını çözebilirsiniz!

**İyi testler! 🚀**
