# 🔌 SQLMap Offline Kurulum Rehberi

## Sorun
Android uygulamanızda internet izni yok veya çalışmıyor. Bu nedenle SQLMap indirilemedi.

## ✅ Çözüm 1: SQLMap'i Assets'e Ekleyin

### Adım 1: SQLMap'i İndirin (Bilgisayarınızda)

```bash
# Bilgisayarınızda:
cd ~/Downloads
wget https://github.com/sqlmapproject/sqlmap/archive/refs/heads/master.zip
unzip master.zip
mv sqlmap-master sqlmap
```

### Adım 2: Android Studio'da Assets Klasörüne Ekleyin

```
1. Android Studio'da projeyi açın
2. app/src/main/assets/ klasörünü oluşturun (yoksa)
3. İndirdiğiniz sqlmap klasörünü assets/ içine kopyalayın

Yapı:
app/
└── src/
    └── main/
        ├── assets/
        │   └── sqlmap/
        │       ├── sqlmap.py
        │       ├── lib/
        │       ├── plugins/
        │       └── ... (tüm SQLMap dosyaları)
        ├── java/
        └── python/
```

### Adım 3: Python Kodunu Güncelleyin

Aşağıdaki kodu kullanın (zaten eklendi):

```python
# sqlmap_installer.py içinde install_from_assets() metodu
```

### Adım 4: Build.gradle Güncelleyin

```gradle
android {
    // ...
    
    sourceSets {
        main {
            python.srcDirs = ["src/main/python"]
            assets.srcDirs = ["src/main/assets"]
        }
    }
    
    defaultConfig {
        // ...
        
        python {
            pip {
                install "requests"
            }
        }
        
        ndk {
            abiFilters "armeabi-v7a", "arm64-v8a"
        }
    }
}
```

---

## ✅ Çözüm 2: Method 9 - Simple SQL Test (İnternet Gerektirmez)

**Method 9** SQLMap kullanmaz, sadece HTTP istekleri yapar.

### Test Arayüzünde:

1. `http://localhost:5000/test` açın
2. "Test 9: Simple SQL (no SQLMap)" butonuna tıklayın
3. Bu yöntem SADECE HTTP istekleri kullanır, SQLMap gerektirmez

### Kotlin'den Kullanım:

```kotlin
// Basit SQL injection testi
val testUrl = "http://target.com/page.php?id=1"

// Test payloads
val payloads = listOf(
    "' OR '1'='1",
    "' UNION SELECT 1--",
    "' AND 1=1--"
)

for (payload in payloads) {
    val testUrlWithPayload = "$testUrl$payload"
    
    // HTTP isteği gönder
    val request = Request.Builder()
        .url(testUrlWithPayload)
        .build()
    
    val response = client.newCall(request).execute()
    
    // SQL hatası kontrolü
    val body = response.body?.string() ?: ""
    val vulnerable = body.contains("sql", ignoreCase = true) ||
                     body.contains("mysql", ignoreCase = true) ||
                     body.contains("syntax", ignoreCase = true)
    
    Log.d("SQLTest", "Payload: $payload, Vulnerable: $vulnerable")
}
```

---

## ✅ Çözüm 3: Önceden Hazırlanmış SQLMap (En Kolay)

### Bilgisayarınızda:

```bash
# 1. SQLMap'i indirin
cd /tmp
git clone https://github.com/sqlmapproject/sqlmap.git

# 2. Android projenize kopyalayın
cd your-android-project
mkdir -p app/src/main/assets
cp -r /tmp/sqlmap app/src/main/assets/

# 3. Build edin
./gradlew assembleDebug
```

### APK'da SQLMap olacak:

```
APK boyutu: ~20-30 MB daha büyük olacak
Avantajı: İnternet gerektirmez
Dezavantajı: APK boyutu artar
```

---

## ✅ Çözüm 4: Minimal SQLMap Stub (Test için)

Eğer sadece TEST yapmak istiyorsanız:

**Test Arayüzünde:**
1. "Method 5: Test Stub" butonuna tıklayın
2. Bu, minimal bir SQLMap stub'ı oluşturur (gerçek SQLMap değil)
3. Execution system'i test etmek için kullanabilirsiniz

---

## 🔧 Hangi Çözümü Seçmeliyim?

### Senaryo 1: Gerçek SQL Injection Testi
→ **Çözüm 1 veya 3**: SQLMap'i assets'e ekleyin

### Senaryo 2: Basit Test
→ **Çözüm 2**: Method 9 - Simple SQL Test kullanın

### Senaryo 3: Execution System Testi
→ **Çözüm 4**: Minimal stub kullanın

---

## 📱 AndroidManifest.xml (İnternet İzni)

Eğer ileride internet kullanmak isterseniz:

```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
```

Ancak şu anda internet olmadan çalışacak çözümler yukarıda.

---

## 🚀 Hızlı Başlangıç (Assets ile)

```bash
# 1. SQLMap'i indirin
wget https://github.com/sqlmapproject/sqlmap/archive/master.zip
unzip master.zip

# 2. Android projenize kopyalayın
cp -r sqlmap-master your-android-project/app/src/main/assets/sqlmap

# 3. Build edin
cd your-android-project
./gradlew clean assembleDebug

# 4. APK'yı kurun
adb install app/build/outputs/apk/debug/app-debug.apk

# 5. Test edin
# Uygulamayı açın ve Method 9 veya assets yüklemesini kullanın
```

---

## ⚠️ Önemli Notlar

1. **Assets boyutu**: SQLMap ~15-20 MB, APK boyutunuz artacak
2. **İnternet izni**: Hedef URL'lere bağlanmak için gerekli (test için)
3. **Method 9**: En basit, internet gerektirmeyen yöntem
4. **Build süresi**: Assets'e SQLMap eklemek build süresini artırabilir

---

## 🎯 Önerilen Yöntem

**Şu anda internet izniniz olmadığı için:**

1. **İlk olarak**: Method 9'u kullanın (Simple SQL Test)
   - Hemen çalışır
   - SQLMap gerektirmez
   - Basit HTTP testleri yapar

2. **İkinci olarak**: SQLMap'i assets'e ekleyin
   - APK'yı yeniden build edin
   - İnternet gerektirmez
   - Tam SQLMap özelliklerine sahip olursunuz

---

## 📞 Yardım

Sorun yaşarsanız:
1. Method 9'u deneyin (en basit)
2. Logları kontrol edin
3. Assets yollarını doğrulayın
