# SQLMap GUI Pro - Android Edition

Android tabanlı SQLMap GUI uygulaması. Chaquopy kullanarak Python SQLMap'i Android cihazlarda çalıştırır.

## Özellikler

- ✅ Modern koyu tema arayüzü
- ✅ SQLMap entegrasyonu ve gerçek zamanlı tarama
- ✅ **GitHub'dan otomatik SQLMap indirme ve güncelleme**
- ✅ Veritabanı, tablo ve sütun keşfi
- ✅ Veri dökümü ve indirme
- ✅ İlerleme takibi ve durum görüntüleme
- ✅ Android WebView ile responsive tasarım
- ✅ Flask backend ile RESTful API
- ✅ Chaquopy Python entegrasyonu
- ✅ SQLMap sürüm yönetimi ve güncelleme kontrolü

## Gereksinimler

- Android 7.0 (API level 24) ve üzeri
- SQLMap kurulu sistem (opsiyonel - uygulama kendi kopyasını kullanabilir)
- İnternet bağlantısı

## Kurulum

1. Proje dosyalarını Android Studio'da açın
2. Gradle sync işlemini tamamlayın
3. Chaquopy bağımlılıklarının yüklendiğinden emin olun
4. Uygulamayı derleyin ve çalıştırın

## Kullanım

1. Uygulamayı açın
2. Hedef URL'yi girin
3. Gerekirse ek parametreler ekleyin
4. "SQLMap Taraması Başlat" butonuna tıklayın
5. Sonuçları gerçek zamanlı olarak takip edin
6. Bulunan veritabanlarını keşfedin
7. Verileri dökümleyin ve indirin

## Geliştirici Notları

### Proje Yapısı

```
app/
├── src/main/
│   ├── java/uz/alien/sqlmapgui/
│   │   ├── SQLMapGUIApplication.kt
│   │   ├── activity/MainActivity.kt
│   │   ├── service/PythonBackgroundService.kt
│   │   └── webview/AndroidJSInterface.kt
│   ├── python/
│   │   ├── main.py (Flask backend)
│   │   └── templates/index.html
│   └── res/
│       ├── layout/
│       ├── values/
│       └── xml/
```

### Teknik Detaylar

- **Flask Backend**: Python Flask sunucusu port 5000'de çalışır
- **WebView**: Android WebView ile web arayüzünü görüntüler
- **Chaquopy**: Python kodunu Android'de çalıştırır
- **SQLMap**: Gerçek SQL injection testleri yapar

## Lisans

Bu proje eğitim amaçlıdır. Yalnızca yasal test ortamlarında kullanın.

## Güvenlik Uyarısı

⚠️ Bu araç yalnızca sahip olduğunuz veya test izni aldığınız sistemlerde kullanılmalıdır.
⚠️ Yetkisiz sistemlerde kullanmak yasaktır ve yasal sonuçları olabilir.
⚠️ Geliştirici hiçbir kötü amaçlı kullanımdan sorumlu değildir.

## Geliştiren

SQLMap GUI Pro - Android Edition
Geliştiren: HeviŞanoger
Versiyon: 2.0