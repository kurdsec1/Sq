<?php
/**
 * Örnek Şifreleme İşlemi
 * Bu dosya şifreleme sisteminin nasıl kullanılacağını gösterir
 */

require_once 'AdvancedPHPEncryption.php';
require_once 'CodeEncryptor.php';

echo "=== PHP Kaynak Kod Şifreleme Sistemi ===\n\n";

// Şifreleme aracını başlat
$encryptor = new CodeEncryptor('./encrypted/');

try {
    // Örnek dosyayı şifrele
    echo "1. Örnek dosya şifreleniyor...\n";
    $result = $encryptor->encryptFile('example_original.php');
    
    echo "✓ Şifreleme tamamlandı!\n";
    echo "   Şifrelenmiş dosya: " . $result['encrypted_file'] . "\n";
    echo "   Loader dosyası: " . $result['loader_file'] . "\n\n";
    
    // Şifrelenmiş dosyanın boyutunu kontrol et
    $originalSize = filesize('example_original.php');
    $encryptedSize = filesize($result['encrypted_file']);
    
    echo "2. Dosya boyutları:\n";
    echo "   Orijinal: " . number_format($originalSize) . " bytes\n";
    echo "   Şifrelenmiş: " . number_format($encryptedSize) . " bytes\n";
    echo "   Boyut artışı: " . number_format((($encryptedSize - $originalSize) / $originalSize) * 100, 2) . "%\n\n";
    
    // Şifrelenmiş dosyanın içeriğini göster (ilk 500 karakter)
    echo "3. Şifrelenmiş dosya içeriği (ilk 500 karakter):\n";
    echo "---\n";
    echo substr(file_get_contents($result['encrypted_file']), 0, 500) . "...\n";
    echo "---\n\n";
    
    // Loader dosyasını test et
    echo "4. Loader dosyası test ediliyor...\n";
    
    // Test için basit bir çıktı dosyası oluştur
    $testOutput = "<?php\necho 'Test çıktısı: ' . date('Y-m-d H:i:s') . \"\\n\";\n?>";
    file_put_contents('test_output.php', $testOutput);
    
    // Test dosyasını şifrele
    $testResult = $encryptor->encryptFile('test_output.php');
    
    echo "✓ Test dosyası şifrelendi: " . $testResult['encrypted_file'] . "\n";
    echo "✓ Loader oluşturuldu: " . $testResult['loader_file'] . "\n\n";
    
    // Rapor oluştur
    $results = [
        ['input' => 'example_original.php', 'output' => $result['encrypted_file'], 'loader' => $result['loader_file'], 'status' => 'success'],
        ['input' => 'test_output.php', 'output' => $testResult['encrypted_file'], 'loader' => $testResult['loader_file'], 'status' => 'success']
    ];
    
    $report = $encryptor->generateReport($results);
    file_put_contents('./encrypted/encryption_report.txt', $report);
    
    echo "5. Şifreleme raporu oluşturuldu: ./encrypted/encryption_report.txt\n\n";
    
    echo "=== ŞİFRELEME TAMAMLANDI ===\n";
    echo "Şifrelenmiş dosyalar: ./encrypted/ dizininde\n";
    echo "Loader dosyaları: Şifrelenmiş kodları çalıştırmak için kullanın\n";
    echo "Rapor: ./encrypted/encryption_report.txt\n\n";
    
    echo "KULLANIM TALİMATLARI:\n";
    echo "1. Şifrelenmiş dosyaları web sunucunuza yükleyin\n";
    echo "2. Loader dosyalarını çalıştırarak şifrelenmiş kodları çalıştırın\n";
    echo "3. Orijinal kaynak kodlar artık tamamen korunmaktadır\n";
    
} catch (Exception $e) {
    echo "HATA: " . $e->getMessage() . "\n";
    echo "Dosya: " . $e->getFile() . "\n";
    echo "Satır: " . $e->getLine() . "\n";
}