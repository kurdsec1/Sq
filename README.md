# 🔍 SQL Injection Tester - Android

## 🎯 Basit ve Güçlü SQL Injection Test Uygulaması

SQLMap karmaşıklığı olmadan, **kendi injection test motorumuz** ile çalışan Android uygulaması.

---

## ✨ Özellikler

### ✅ SQL Injection Testleri
- **Boolean-based** injection
- **Error-based** injection  
- **Union-based** injection
- **Time-based** injection (yakında)

### ✅ Database Bilgileri
- Veritabanı isimlerini çıkarma
- Tablo isimlerini listeleme
- Sütun bilgilerini alma

### ✅ Kullanıcı Dostu Arayüz
- Modern ve basit tasarım
- Anında sonuçlar
- Detaylı zafiyet raporları
- Test geçmişi

---

## 🚀 Nasıl Kullanılır?

### 1. APK Oluştur

```bash
# Projeyi aç
unzip SQLi-Tester-v1-SIMPLE.zip

# Android Studio'da aç
Android Studio -> File -> Open -> [klasör]

# APK oluştur
Build -> Build Bundle(s) / APK(s) -> Build APK(s)
```

### 2. Uygulamayı Kullan

1. **APK'yı cihaza yükle**
2. **Uygulamayı aç**
3. **Test URL'si gir:**
   ```
   http://testphp.vulnweb.com/artists.php?artist=1
   ```
4. **"Taramayı Başlat"** butonuna tıkla
5. **Sonuçları görüntüle!**

---

## 📋 Ne Yapar?

### Otomatik Test Senaryoları

1. **Boolean-based Test**
   ```
   ' OR '1'='1    (TRUE)
   ' AND '1'='0   (FALSE)
   ```
   Eğer farklı sonuç dönerse → Zafiyet var!

2. **Error-based Test**
   ```
   '
   ''
   '"'
   ```
   SQL hata mesajı görünürse → Zafiyet var!

3. **Union-based Test**
   ```
   ' UNION SELECT NULL--
   ' UNION SELECT NULL,NULL--
   ' UNION SELECT NULL,NULL,NULL--
   ```
   Başarılı olursa → Database bilgisi çıkarılabilir!

### Çıkarılabilen Bilgiler

- ✅ **Veritabanı isimleri**
  ```sql
  UNION SELECT schema_name FROM information_schema.schemata
  ```

- ✅ **Tablo isimleri**
  ```sql
  UNION SELECT table_name FROM information_schema.tables
  ```

- ✅ **Sütun isimleri**
  ```sql
  UNION SELECT column_name FROM information_schema.columns
  ```

---

## 🎨 Ekran Görüntüleri

### Ana Ekran
- Modern gradient arka plan
- Temiz input alanı
- Büyük "Taramayı Başlat" butonu

### Sonuç Ekranı
- ✅ Güvenli / ⚠️ Zafiyetli badge
- Test sayısı ve süre
- Bulunan zafiyetler listesi
- Database ve tablo listesi

---

## 🔧 Teknik Detaylar

### Teknoloji Stack
- **Android**: Kotlin/Java
- **Backend**: Python + Flask (Chaquopy)
- **Scanner**: Özel SQL Injection motoru

### Dosya Yapısı
```
app/src/main/python/
├── main.py              # Flask API
├── sqli_scanner.py      # SQL Injection motoru
└── templates/
    └── index.html       # Modern UI
```

### Scanner Özellikleri
- 15+ farklı payload
- MySQL, PostgreSQL, MSSQL desteği
- Akıllı hata tespiti (regex patterns)
- Otomatik database extraction

---

## 📊 Test Örnekleri

### Başarılı Test Sonucu
```
⚠️ ZAFİYET TESPİT EDİLDİ

Test Sayısı: 15
Süre: 3.42 saniye

🔴 Bulunan Zafiyetler:
- Boolean-based
  Parametre: artist
  Payload: ' OR '1'='1

- Union-based
  Parametre: artist
  Payload: ' UNION SELECT NULL,NULL--
  Sütun Sayısı: 2

📊 Bulunan Veritabanları:
- acuart
- information_schema

📋 Bulunan Tablolar:
- artists
- carts
- products
- users
```

---

## ⚠️ Yasal Uyarı

Bu araç **sadece eğitim amaçlıdır** ve **kendi sistemlerinizi test etmek** için kullanılmalıdır.

❌ İzinsiz sistemleri test etmek **yasadışıdır**
✅ Sadece izin aldığınız sistemleri test edin
✅ Test siteleri kullanın: `testphp.vulnweb.com`

---

## 🎯 Avantajlar

### SQLMap'e Göre:
- ✅ **Çok daha basit** - Karmaşık kurulum yok
- ✅ **Hafif** - Sadece 104 KB
- ✅ **Anlaşılır** - Açık kaynak, okunabilir kod
- ✅ **Hızlı** - Gereksiz testler yok
- ✅ **Android Native** - Subprocess sorunları yok

### Kendi Motorumuz:
- ✅ Argparse çakışması YOK
- ✅ Exit code hataları YOK
- ✅ Bağımlılık sorunları YOK
- ✅ %100 kontrol altında

---

## 🚀 Gelecek Özellikler

- [ ] Time-based injection test
- [ ] Blind SQL injection
- [ ] POST parametre testleri
- [ ] Cookie/Header injection
- [ ] WAF bypass payloadlar
- [ ] Data extraction (tam veri çekme)
- [ ] PDF rapor oluşturma

---

## 📞 Destek

Herhangi bir sorun yaşarsanız:
1. Uygulama loglarını kontrol edin
2. Test URL'sinin doğru olduğundan emin olun
3. İnternet bağlantınızı kontrol edin

---

## 🎉 Başarılar!

**Basit, hızlı ve etkili SQL Injection testleri!**

*Dosya: `/app/SQLi-Tester-v1-SIMPLE.zip`*
