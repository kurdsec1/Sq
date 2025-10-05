<?php
/**
 * PHP Kaynak Kod Şifreleme Aracı
 * Bu araç PHP dosyalarınızı şifreler ve korur
 */

require_once 'AdvancedPHPEncryption.php';

class CodeEncryptor {
    
    private $encryption;
    private $outputDir;
    
    public function __construct($outputDir = './encrypted/') {
        $this->encryption = new AdvancedPHPEncryption();
        $this->outputDir = rtrim($outputDir, '/') . '/';
        
        // Çıktı dizinini oluştur
        if (!is_dir($this->outputDir)) {
            mkdir($this->outputDir, 0755, true);
        }
    }
    
    /**
     * Tek bir PHP dosyasını şifreler
     */
    public function encryptFile($inputFile, $outputFile = null) {
        if (!file_exists($inputFile)) {
            throw new Exception("Dosya bulunamadı: $inputFile");
        }
        
        $phpCode = file_get_contents($inputFile);
        $encryptedCode = $this->encryption->encryptPHPCode($phpCode);
        
        if (!$outputFile) {
            $outputFile = $this->outputDir . basename($inputFile, '.php') . '_encrypted.php';
        }
        
        $this->encryption->saveEncryptedCode($encryptedCode, $outputFile);
        
        // Loader oluştur
        $loaderFile = $this->outputDir . 'loader_' . basename($inputFile, '.php') . '.php';
        $this->encryption->createLoader($outputFile, $loaderFile);
        
        return [
            'encrypted_file' => $outputFile,
            'loader_file' => $loaderFile
        ];
    }
    
    /**
     * Dizindeki tüm PHP dosyalarını şifreler
     */
    public function encryptDirectory($inputDir, $recursive = true) {
        $files = $this->getPHPFiles($inputDir, $recursive);
        $results = [];
        
        foreach ($files as $file) {
            try {
                $relativePath = str_replace($inputDir, '', $file);
                $relativePath = ltrim($relativePath, '/');
                
                $outputFile = $this->outputDir . $relativePath;
                $outputDir = dirname($outputFile);
                
                if (!is_dir($outputDir)) {
                    mkdir($outputDir, 0755, true);
                }
                
                $result = $this->encryptFile($file, $outputFile);
                $results[] = [
                    'input' => $file,
                    'output' => $result['encrypted_file'],
                    'loader' => $result['loader_file'],
                    'status' => 'success'
                ];
                
                echo "✓ Şifrelendi: $file\n";
                
            } catch (Exception $e) {
                $results[] = [
                    'input' => $file,
                    'error' => $e->getMessage(),
                    'status' => 'error'
                ];
                
                echo "✗ Hata: $file - " . $e->getMessage() . "\n";
            }
        }
        
        return $results;
    }
    
    /**
     * Dizindeki PHP dosyalarını bulur
     */
    private function getPHPFiles($dir, $recursive = true) {
        $files = [];
        $iterator = $recursive ? 
            new RecursiveIteratorIterator(new RecursiveDirectoryIterator($dir)) :
            new DirectoryIterator($dir);
        
        foreach ($iterator as $file) {
            if ($file->isFile() && $file->getExtension() === 'php') {
                $files[] = $file->getPathname();
            }
        }
        
        return $files;
    }
    
    /**
     * Şifreleme raporu oluşturur
     */
    public function generateReport($results) {
        $report = "PHP Kod Şifreleme Raporu\n";
        $report .= "========================\n\n";
        $report .= "Tarih: " . date('Y-m-d H:i:s') . "\n\n";
        
        $successCount = 0;
        $errorCount = 0;
        
        foreach ($results as $result) {
            if ($result['status'] === 'success') {
                $successCount++;
                $report .= "✓ BAŞARILI: " . $result['input'] . "\n";
                $report .= "  → Şifrelenmiş: " . $result['output'] . "\n";
                $report .= "  → Loader: " . $result['loader'] . "\n\n";
            } else {
                $errorCount++;
                $report .= "✗ HATA: " . $result['input'] . "\n";
                $report .= "  → Hata: " . $result['error'] . "\n\n";
            }
        }
        
        $report .= "ÖZET:\n";
        $report .= "Başarılı: $successCount\n";
        $report .= "Hatalı: $errorCount\n";
        $report .= "Toplam: " . count($results) . "\n";
        
        return $report;
    }
    
    /**
     * Batch şifreleme işlemi
     */
    public function batchEncrypt($config) {
        $results = [];
        
        if (isset($config['files'])) {
            foreach ($config['files'] as $file) {
                try {
                    $result = $this->encryptFile($file);
                    $results[] = array_merge($result, ['input' => $file, 'status' => 'success']);
                } catch (Exception $e) {
                    $results[] = ['input' => $file, 'error' => $e->getMessage(), 'status' => 'error'];
                }
            }
        }
        
        if (isset($config['directories'])) {
            foreach ($config['directories'] as $dir) {
                $dirResults = $this->encryptDirectory($dir, $config['recursive'] ?? true);
                $results = array_merge($results, $dirResults);
            }
        }
        
        return $results;
    }
}

// Komut satırı kullanımı
if (php_sapi_name() === 'cli') {
    $encryptor = new CodeEncryptor();
    
    if ($argc < 2) {
        echo "Kullanım: php CodeEncryptor.php <dosya_veya_dizin> [çıktı_dizini]\n";
        echo "Örnekler:\n";
        echo "  php CodeEncryptor.php myfile.php\n";
        echo "  php CodeEncryptor.php ./src/\n";
        echo "  php CodeEncryptor.php ./src/ ./encrypted/\n";
        exit(1);
    }
    
    $input = $argv[1];
    $outputDir = $argv[2] ?? './encrypted/';
    
    $encryptor = new CodeEncryptor($outputDir);
    
    try {
        if (is_file($input)) {
            $result = $encryptor->encryptFile($input);
            echo "Şifreleme tamamlandı!\n";
            echo "Şifrelenmiş dosya: " . $result['encrypted_file'] . "\n";
            echo "Loader dosyası: " . $result['loader_file'] . "\n";
        } elseif (is_dir($input)) {
            $results = $encryptor->encryptDirectory($input);
            $report = $encryptor->generateReport($results);
            
            file_put_contents($outputDir . 'encryption_report.txt', $report);
            echo $report;
        } else {
            echo "Hata: Geçersiz dosya veya dizin: $input\n";
            exit(1);
        }
    } catch (Exception $e) {
        echo "Hata: " . $e->getMessage() . "\n";
        exit(1);
    }
}