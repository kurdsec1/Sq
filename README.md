# Gelişmiş PHP Kaynak Kod Şifreleme Sistemi

Bu sistem, PHP kaynak kodlarınızı tamamen okunamaz hale getiren gelişmiş bir şifreleme çözümüdür.

## Özellikler

### 🔐 Güçlü Şifreleme
- **AES-256-CBC** şifreleme algoritması
- **Çoklu katman şifreleme** (AES + XOR + ROT13 + Base64)
- **Rastgele IV** (Initialization Vector) kullanımı
- **SHA-256** tabanlı anahtar üretimi

### 🛡️ Kod Obfuscation
- Değişken isimlerini rastgele isimlerle değiştirme
- Fonksiyon isimlerini obfuscate etme
- String literal'ları şifreleme
- Kod optimizasyonu ve temizleme

### 🔒 Güvenlik Korumaları
- **Anti-debugging** koruması
- **Anti-tampering** kontrolü
- **Domain kontrolü**
- **IP adresi kontrolü**
- **Execution time** limiti
- **Memory usage** kontrolü
- Tehlikeli fonksiyonları devre dışı bırakma

### 📁 Dosya Yönetimi
- Tek dosya şifreleme
- Dizin bazlı toplu şifreleme
- Otomatik loader oluşturma
- Detaylı şifreleme raporu

## Kurulum

1. Dosyaları web sunucunuza yükleyin
2. PHP 7.4+ gereklidir
3. OpenSSL extension aktif olmalıdır

```bash
# Gerekli dizinleri oluşturun
mkdir encrypted logs cache
chmod 755 encrypted logs cache
```

## Kullanım

### 1. Tek Dosya Şifreleme

```php
<?php
require_once 'CodeEncryptor.php';

$encryptor = new CodeEncryptor('./encrypted/');
$result = $encryptor->encryptFile('myfile.php');

echo "Şifrelenmiş dosya: " . $result['encrypted_file'];
echo "Loader dosyası: " . $result['loader_file'];
?>
```

### 2. Dizin Şifreleme

```php
<?php
require_once 'CodeEncryptor.php';

$encryptor = new CodeEncryptor('./encrypted/');
$results = $encryptor->encryptDirectory('./src/');

foreach ($results as $result) {
    if ($result['status'] === 'success') {
        echo "✓ " . $result['input'] . " şifrelendi\n";
    }
}
?>
```

### 3. Komut Satırı Kullanımı

```bash
# Tek dosya şifreleme
php CodeEncryptor.php myfile.php

# Dizin şifreleme
php CodeEncryptor.php ./src/

# Özel çıktı dizini
php CodeEncryptor.php ./src/ ./encrypted/
```

### 4. Örnek Çalıştırma

```bash
php encrypt_example.php
```

## Dosya Yapısı

```
project/
├── AdvancedPHPEncryption.php    # Ana şifreleme sınıfı
├── CodeEncryptor.php            # Şifreleme aracı
├── SecureLoader.php             # Güvenli loader sistemi
├── loader_config.php            # Loader yapılandırması
├── example_original.php         # Örnek dosya
├── encrypt_example.php          # Örnek kullanım
├── encrypted/                   # Şifrelenmiş dosyalar
│   ├── example_original_encrypted.php
│   ├── loader_example_original.php
│   └── encryption_report.txt
├── logs/                        # Güvenlik logları
└── cache/                       # Cache dosyaları
```

## Güvenlik Özellikleri

### Anti-Debugging
- Xdebug kontrolü
- Zend Optimizer kontrolü
- Memory usage kontrolü
- Execution time kontrolü

### Anti-Tampering
- Dosya bütünlük kontrolü
- Boyut kontrolü
- Okuma izni kontrolü

### Domain/IP Kontrolü
- İzin verilen domainler listesi
- IP adresi kontrolü
- User-Agent kontrolü

## Yapılandırma

`loader_config.php` dosyasını düzenleyerek güvenlik ayarlarını özelleştirebilirsiniz:

```php
return [
    'allowed_domains' => ['yourdomain.com'],
    'max_execution_time' => 30,
    'memory_limit' => '128M',
    'security' => [
        'anti_debugging' => true,
        'ip_check' => false,
        'max_file_size' => 10
    ]
];
```

## Şifrelenmiş Kod Çalıştırma

Şifrelenmiş kodları çalıştırmak için loader dosyalarını kullanın:

```php
<?php
require_once 'SecureLoader.php';

$loader = new SecureLoader();
$output = $loader->loadEncryptedFile('encrypted/myfile_encrypted.php');
echo $output;
?>
```

## Önemli Notlar

⚠️ **Güvenlik Uyarıları:**
- Orijinal dosyalarınızı yedekleyin
- Şifreleme anahtarlarını güvenli saklayın
- Loader dosyalarını sadece güvenilir sunucularda çalıştırın
- Düzenli olarak güvenlik loglarını kontrol edin

🔧 **Teknik Gereksinimler:**
- PHP 7.4 veya üzeri
- OpenSSL extension
- Zlib extension
- JSON extension

## Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## Destek

Herhangi bir sorun yaşarsanız, lütfen güvenlik loglarını kontrol edin ve gerekli yapılandırmaları yapın.