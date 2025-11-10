# SQLMap GUI Pro - Android Edition

Android tabanlı SQLMap GUI uygulaması. Chaquopy kullanarak Python SQLMap'i Android cihazlarda çalıştırır.

## 🚀 Özellikler

- ✅ Modern koyu tema arayüzü
- ✅ **Otomatik SQLMap indirme ve kurulum**
- ✅ GitHub'dan otomatik güncelleme
- ✅ Veritabanı, tablo ve sütun keşfi
- ✅ Veri dökümü ve indirme
- ✅ İlerleme takibi ve durum görüntüleme
- ✅ Flask backend ile RESTful API
- ✅ Chaquopy Python entegrasyonu (Python 3.8)
- ✅ SQLMap sürüm yönetimi

## 📋 Gereksinimler

- Android Studio Arctic Fox veya üzeri
- Android 7.0 (API level 24) ve üzeri
- İnternet bağlantısı (SQLMap indirmek için)
- En az 2GB RAM

## 🛠️ Kurulum

### 1. Projeyi Android Studio'da Açın

```bash
1. Android Studio'yu açın
2. "Open an Existing Project" seçin
3. SQLMap klasörünü seçin
```

### 2. Gradle Sync

```
Tools → Android → Sync Project with Gradle Files
```

### 3. Chaquopy Bağımlılıkları

İlk build sırasında Chaquopy otomatik olarak:
- Python 3.8 runtime
- Flask 2.3.0
- Requests 2.31.0
- Werkzeug 2.3.0

paketlerini indirecek.

### 4. Build ve Run

```
Build → Make Project
Run → Run 'app'
```

## 📱 İlk Çalıştırma

1. **Uygulama İlk Açılış:**
   - Flask sunucusu otomatik başlar (Port 5000)
   - SQLMap henüz kurulu değilse otomatik indirilir
   - İndirme GitHub'dan yapılır (~15-20MB)

2. **SQLMap Kurulumu:**
   - İlk tarama başlatıldığında otomatik kurulur
   - "Install SQLMap" butonuna manuel tıklayabilirsiniz
   - Kurulum durumunu kontrol panel'den görebilirsiniz

## 🎯 Kullanım

### Temel Tarama

1. Hedef URL girin:
   ```
   http://testsite.com/page.php?id=1
   ```

2. "SQLMap Taraması Başlat" butonuna tıklayın

3. Gerçek zamanlı çıktıyı izleyin

4. Bulunan veritabanlarını keşfedin

### Gelişmiş Parametreler

Ek parametre alanına şunları ekleyebilirsiniz:
```
--dbs --batch --level 3 --risk 2
```

### Veri Dökümü

1. Veritabanı seçin
2. Tablo seçin
3. Sütunları işaretleyin
4. "Dump Data" tıklayın
5. Sonuçları indirin

## 🔧 Teknik Detaylar

### Proje Yapısı

```
app/
├── src/main/
│   ├── java/uz/alien/easychaquopy/
│   │   ├── SQLMapGUIApplication.kt
│   │   ├── activity/MainActivity.kt
│   │   └── activity/SQLMapActivity.kt
│   ├── python/
│   │   ├── main.py              # Flask ana sunucu
│   │   ├── github_manager.py   # SQLMap indirme yöneticisi
│   │   ├── sqlmap_api.py       # SQLMap API wrapper
│   │   └── sqlmap_parser.py    # Çıktı parser
│   └── res/
│       ├── layout/
│       ├── values/
│       └── xml/
└── build.gradle
```

### Python Bağımlılıkları

- **Flask 2.3.0** - Web framework
- **Requests 2.31.0** - HTTP client
- **Werkzeug 2.3.0** - WSGI utility

### Android Bağımlılıkları

- **Chaquopy 15.0.1** - Python runtime
- **AndroidX Core 1.9.0**
- **Material Design 1.8.0**
- **ConstraintLayout 2.1.4**

## 🐛 Sorun Giderme

### SQLMap Bulunamadı Hatası

**Çözüm:**
1. Ayarlar → "Install SQLMap" tıklayın
2. İnternet bağlantısını kontrol edin
3. Uygulamayı yeniden başlatın

### Build Hataları

**AndroidX Hatası:**
```
Set `android.useAndroidX=true` in gradle.properties
```
✅ Bu ayar zaten yapılandırılmış

**Chaquopy Hatası:**
```
Could not find com.chaquo.python:gradle
```
✅ Maven repository otomatik eklendi

### Runtime Hataları

**Flask Başlatılamıyor:**
- Uygulamayı tamamen kapatıp yeniden açın
- Cache temizleyin: Settings → Apps → SQLMap → Clear Cache

**SQLMap Çalışmıyor:**
- SQLMap klasörünü kontrol edin: `/data/data/uz.alien.easychaquopy/files/sqlmap/`
- Manuel indirme: Ayarlar → "Reinstall SQLMap"

## 🔒 Güvenlik Uyarısı

⚠️ **ÖNEMLİ:** Bu araç yalnızca:
- Sahip olduğunuz sistemlerde
- Test izni aldığınız ortamlarda
- Eğitim amaçlı kullanılmalıdır

❌ **YASAK:** Yetkisiz sistemlerde kullanmak yasadışıdır ve ciddi yasal sonuçları olabilir.

## 📝 Lisans

Bu proje eğitim amaçlıdır. Kötü niyetli kullanımdan geliştirici sorumlu değildir.

## 👨‍💻 Geliştirici

**SQLMap GUI Pro - Android Edition**
- Geliştiren: HeviŞanoger
- Versiyon: 2.1
- Python Backend: Flask + SQLMap
- Android: Kotlin + Chaquopy

## 🔗 Bağlantılar

- [SQLMap GitHub](https://github.com/sqlmapproject/sqlmap)
- [Chaquopy Docs](https://chaquo.com/chaquopy/doc/current/)
- [Flask Docs](https://flask.palletsprojects.com/)

## 📞 Destek

Sorularınız için:
1. GitHub Issues açın
2. README'yi tekrar okuyun
3. Sorun Giderme bölümüne bakın

---

**Not:** İlk kurulumda SQLMap indirme nedeniyle uygulama başlangıcı 1-2 dakika sürebilir. Sabırlı olun!
