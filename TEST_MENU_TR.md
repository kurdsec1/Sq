# 🧪 SQLMap Test Menüsü Kullanım Kılavuzu

## Genel Bakış

Test menüsü, Android uygulamanızda SQLMap'in farklı yöntemlerle nasıl çalıştığını test etmenizi sağlar. Bu sayede hangi yöntemin cihazınızda en iyi çalıştığını görebilirsiniz.

## Test Edilen Yöntemler

Test menüsü aşağıdaki 6 farklı yöntemi test eder:

### 1. Method 1: subprocess.Popen (list command)
```python
command = [sys.executable, 'sqlmap.py', '-u', url, '--batch', '--dbs']
process = subprocess.Popen(command, stdout=PIPE, stderr=PIPE)
```
**En önerilen yöntem** - Android Chaquopy ile en uyumlu

### 2. Method 2: subprocess.Popen (shell=True)
```python
command = f"{sys.executable} sqlmap.py -u {url} --batch --dbs"
process = subprocess.Popen(command, shell=True, stdout=PIPE)
```
Shell komutu olarak çalıştırma

### 3. Method 3: subprocess.run (list command)
```python
result = subprocess.run([sys.executable, 'sqlmap.py', '-u', url], 
                       capture_output=True, timeout=30)
```
Tek seferde çalıştırma (bekleme)

### 4. Method 4: subprocess.run (shell=True)
```python
result = subprocess.run(f"{sys.executable} sqlmap.py -u {url}", 
                       shell=True, capture_output=True)
```
Shell ile tek seferde çalıştırma

### 5. Method 5: os.system
```python
os.system(f"{sys.executable} sqlmap.py -u {url} > output.txt 2>&1")
```
Sistem komutu olarak çalıştırma

### 6. Method 6: Python direct execution
```python
import sqlmap
# SQLMap'i modül olarak çalıştırma
```
Doğrudan Python modülü olarak import etme

---

## 🌐 Web Arayüzü Kullanımı

### 1. Flask Sunucusunu Başlatın

Android uygulamanızda Flask sunucusu otomatik başlar. Tarayıcıdan test etmek için:

```bash
# Python ortamında
cd /app/app/src/main/python
python main.py
```

### 2. Test Menüsüne Erişin

Tarayıcınızda aşağıdaki URL'yi açın:
```
http://localhost:5000/test
```

### 3. Test Başlatın

1. **Test URL'si girin** (veya varsayılanı kullanın):
   ```
   http://testphp.vulnweb.com/artists.php?artist=1
   ```

2. **"🚀 Testleri Başlat"** butonuna tıklayın

3. **Sonuçları bekleyin** (1-2 dakika sürer)

4. **Sonuçları görüntüleyin**:
   - ✅ Çalışan yöntemler (yeşil)
   - ❌ Başarısız yöntemler (kırmızı)
   - 🎯 Önerilen en hızlı yöntem

### 4. Detaylı Sonuçlar

Her yöntem için:
- ✅/❌ Başarı durumu
- ⏱️ Çalışma süresi
- 📝 Kullanılan komut
- 📋 Log çıktısı
- ⚠️ Hata mesajları (varsa)

---

## 📱 Android Uygulamasında Kullanım

### API Endpoint'leri

Android uygulamanızdan test menüsünü kullanmak için:

#### 1. Testleri Başlatma

```kotlin
// POST /test_methods
val formData = FormBody.Builder()
    .add("test_url", "http://testphp.vulnweb.com/artists.php?artist=1")
    .build()

val request = Request.Builder()
    .url("http://localhost:5000/test_methods")
    .post(formData)
    .build()
```

**Response:**
```json
{
  "status": "running",
  "message": "Testler başlatıldı",
  "test_url": "http://...",
  "sqlmap_path": "/path/to/sqlmap.py"
}
```

#### 2. Sonuçları Alma

```kotlin
// GET /test_results
val request = Request.Builder()
    .url("http://localhost:5000/test_results")
    .build()
```

**Response:**
```json
{
  "status": "completed",
  "total_methods": 6,
  "working_methods_count": 3,
  "failed_methods_count": 3,
  "working_methods": [
    {
      "id": "method_1",
      "name": "subprocess.Popen (list command)",
      "execution_time": 12.5,
      "command": "python sqlmap.py -u http://...",
      "output_preview": "..."
    }
  ],
  "best_method": {
    "id": "method_1",
    "name": "subprocess.Popen (list command)",
    "execution_time": 12.5
  },
  "recommendation": "subprocess.Popen (list command)"
}
```

#### 3. Belirli Bir Yöntemi Kullanarak Tarama

```kotlin
// POST /run_sqlmap_with_method
val formData = FormBody.Builder()
    .add("target_url", "http://example.com/page.php?id=1")
    .add("method_id", "method_1")
    .add("additional_params", "--level=3")
    .build()
```

---

## 🔧 Kotlin/Java Entegrasyonu

### Test Aktivitesi Örneği

```kotlin
class SQLMapTestActivity : AppCompatActivity() {
    
    private lateinit var testButton: Button
    private lateinit var resultsTextView: TextView
    private val baseUrl = "http://localhost:5000"
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_test)
        
        testButton = findViewById(R.id.testButton)
        resultsTextView = findViewById(R.id.resultsTextView)
        
        testButton.setOnClickListener {
            startTests()
        }
    }
    
    private fun startTests() {
        testButton.isEnabled = false
        resultsTextView.text = "Testler çalıştırılıyor..."
        
        lifecycleScope.launch {
            try {
                // Start tests
                val response = withContext(Dispatchers.IO) {
                    val formData = FormBody.Builder()
                        .add("test_url", "http://testphp.vulnweb.com/artists.php?artist=1")
                        .build()
                    
                    val request = Request.Builder()
                        .url("$baseUrl/test_methods")
                        .post(formData)
                        .build()
                    
                    client.newCall(request).execute()
                }
                
                if (response.isSuccessful) {
                    // Poll for results
                    delay(3000) // Wait 3 seconds
                    checkResults()
                } else {
                    resultsTextView.text = "Hata: ${response.code}"
                    testButton.isEnabled = true
                }
                
            } catch (e: Exception) {
                resultsTextView.text = "Hata: ${e.message}"
                testButton.isEnabled = true
            }
        }
    }
    
    private fun checkResults() {
        lifecycleScope.launch {
            try {
                val response = withContext(Dispatchers.IO) {
                    val request = Request.Builder()
                        .url("$baseUrl/test_results")
                        .build()
                    
                    client.newCall(request).execute()
                }
                
                if (response.isSuccessful) {
                    val json = JSONObject(response.body?.string() ?: "")
                    
                    if (json.getString("status") == "completed") {
                        displayResults(json)
                        testButton.isEnabled = true
                    } else {
                        // Still running, check again
                        delay(3000)
                        checkResults()
                    }
                }
                
            } catch (e: Exception) {
                resultsTextView.text = "Hata: ${e.message}"
                testButton.isEnabled = true
            }
        }
    }
    
    private fun displayResults(json: JSONObject) {
        val workingCount = json.getInt("working_methods_count")
        val failedCount = json.getInt("failed_methods_count")
        val best = json.optJSONObject("best_method")
        
        val result = StringBuilder()
        result.append("Test Sonuçları\n")
        result.append("="*40 + "\n\n")
        result.append("✅ Çalışan: $workingCount\n")
        result.append("❌ Başarısız: $failedCount\n\n")
        
        if (best != null) {
            result.append("🎯 Önerilen Yöntem:\n")
            result.append("${best.getString("name")}\n")
            result.append("Süre: ${best.getDouble("execution_time")}s\n\n")
        }
        
        // Working methods
        val working = json.getJSONArray("working_methods")
        if (working.length() > 0) {
            result.append("Çalışan Yöntemler:\n")
            for (i in 0 until working.length()) {
                val method = working.getJSONObject(i)
                result.append("• ${method.getString("name")}\n")
                result.append("  ${method.getDouble("execution_time")}s\n")
            }
        }
        
        resultsTextView.text = result.toString()
    }
}
```

---

## 🐛 Sorun Giderme

### "INTERNAL SERVER ERROR" Hatası

**Sebep:** SQLMap komutu çalıştırılamıyor

**Çözüm:**
1. Test menüsünü kullanarak hangi yöntemin çalıştığını kontrol edin
2. Çalışan yöntemi kullanarak tarama başlatın
3. Log çıktılarını inceleyin

### SQLMap Bulunamadı Hatası

**Sebep:** SQLMap henüz indirilmemiş

**Çözüm:**
```kotlin
// SQLMap'i kur
POST /install_sqlmap
```

### Tüm Yöntemler Başarısız

**Sebep:** Python çalışma ortamı sorunu

**Çözüm:**
1. Python yolunu kontrol edin
2. SQLMap dosyalarının varlığını doğrulayın
3. Chaquopy konfigürasyonunu kontrol edin

---

## 📊 Log Çıktıları

Test sırasında Flask backend detaylı log üretir:

```
🚀 Flask sunucusu başlatılıyor...
🔍 SQLMap kontrol ediliyor...
✅ SQLMap ready at: /data/data/.../sqlmap/sqlmap.py
✅ Hazır!

🧪 Starting SQLMap method tests...
============================================================
Testing: subprocess.Popen (list command)
============================================================
Command: python /path/to/sqlmap.py -u http://... --batch --dbs
🚀 Executing SQLMap...
✅ subprocess.Popen (list command) - BAŞARILI!
```

Android logcat'te görmek için:
```bash
adb logcat | grep -E "(SQLMap|Flask|Python)"
```

---

## 🎯 En İyi Uygulamalar

1. **İlk Kullanımda Test Edin**
   - Uygulamayı ilk defa çalıştırdığınızda test menüsünü kullanın
   - En hızlı yöntemi belirleyin
   - Bu yöntemi varsayılan olarak kullanın

2. **Her Cihazda Test Edin**
   - Farklı Android sürümleri farklı davranabilir
   - Test sonuçlarını cihaza özgü olarak saklayın

3. **Log Çıktılarını Kaydedin**
   - Hata durumunda debug için kullanın
   - Performans optimizasyonu için analiz edin

4. **Timeout Değerlerini Ayarlayın**
   - Yavaş bağlantılarda timeout süresini artırın
   - Test yöntemlerinde timeout parametresini değiştirin

---

## 📝 Notlar

- Test işlemi 1-2 dakika sürebilir
- İnternet bağlantısı gereklidir
- İlk test için SQLMap'in indirilmesi gerekir
- Her yöntem gerçek bir SQL injection testi yapar
- Test URL'si güvenli bir test sitesidir (testphp.vulnweb.com)

---

## 🔗 İlgili Dosyalar

- `/app/app/src/main/python/test_sqlmap_methods.py` - Test implementasyonu
- `/app/app/src/main/python/main.py` - Flask endpoints
- `/app/app/src/main/python/templates/test_menu.html` - Web arayüzü
- `/app/test_backend.py` - Backend test scripti

---

## 💡 İpuçları

1. **Hızlı Test:** Sadece en popüler yöntemleri test etmek için custom endpoint oluşturun
2. **Otomatik Seçim:** İlk başarılı yöntemi otomatik olarak varsayılan yapın
3. **Cache:** Test sonuçlarını SharedPreferences'ta saklayın
4. **Bildirimler:** Uzun süren testler için bildirim gösterin

---

**Test menüsü sayesinde SQLMap'in cihazınızda en iyi nasıl çalıştığını keşfedebilir ve "INTERNAL SERVER ERROR" gibi hataları çözebilirsiniz!** 🎉
