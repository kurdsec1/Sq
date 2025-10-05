<?php
/**
 * Gelişmiş PHP Kaynak Kod Şifreleme Sistemi
 * Bu sınıf PHP kodlarını tamamen okunamaz hale getirir
 */

class AdvancedPHPEncryption {
    
    private $encryptionKey;
    private $iv;
    private $cipher = 'AES-256-CBC';
    
    public function __construct($key = null) {
        $this->encryptionKey = $key ?: $this->generateSecureKey();
        $this->iv = random_bytes(16);
    }
    
    /**
     * Güvenli rastgele anahtar oluşturur
     */
    private function generateSecureKey() {
        return hash('sha256', uniqid(mt_rand(), true) . microtime(true), true);
    }
    
    /**
     * PHP kodunu şifreler ve obfuscate eder
     */
    public function encryptPHPCode($phpCode) {
        // 1. PHP kodunu temizle ve optimize et
        $cleanedCode = $this->cleanPHPCode($phpCode);
        
        // 2. Kod obfuscation uygula
        $obfuscatedCode = $this->obfuscateCode($cleanedCode);
        
        // 3. Çoklu katman şifreleme
        $encryptedData = $this->multiLayerEncryption($obfuscatedCode);
        
        // 4. Base64 ve hex encoding
        $encodedData = $this->encodeData($encryptedData);
        
        // 5. Anti-debugging ve anti-tampering koruması ekle
        $protectedData = $this->addProtection($encodedData);
        
        return $protectedData;
    }
    
    /**
     * PHP kodunu temizler ve optimize eder
     */
    private function cleanPHPCode($code) {
        // Yorumları kaldır
        $code = preg_replace('/\/\*.*?\*\//s', '', $code);
        $code = preg_replace('/\/\/.*$/m', '', $code);
        $code = preg_replace('/#.*$/m', '', $code);
        
        // Gereksiz boşlukları temizle
        $code = preg_replace('/\s+/', ' ', $code);
        $code = trim($code);
        
        return $code;
    }
    
    /**
     * Kod obfuscation uygular
     */
    private function obfuscateCode($code) {
        // Değişken isimlerini rastgele isimlerle değiştir
        $variables = [];
        preg_match_all('/\$[a-zA-Z_][a-zA-Z0-9_]*/', $code, $matches);
        
        foreach ($matches[0] as $var) {
            if (!isset($variables[$var])) {
                $variables[$var] = '$' . $this->generateRandomName();
            }
        }
        
        $code = str_replace(array_keys($variables), array_values($variables), $code);
        
        // String literal'ları şifrele
        $code = preg_replace_callback('/"([^"\\\\]*(?:\\\\.[^"\\\\]*)*)"/', function($matches) {
            return '"' . base64_encode($matches[1]) . '"';
        }, $code);
        
        // Fonksiyon isimlerini obfuscate et
        $code = preg_replace_callback('/function\s+([a-zA-Z_][a-zA-Z0-9_]*)/', function($matches) {
            return 'function ' . $this->generateRandomName();
        }, $code);
        
        return $code;
    }
    
    /**
     * Çoklu katman şifreleme
     */
    private function multiLayerEncryption($data) {
        // Katman 1: AES-256-CBC
        $encrypted1 = openssl_encrypt($data, $this->cipher, $this->encryptionKey, 0, $this->iv);
        
        // Katman 2: XOR şifreleme
        $xorKey = random_bytes(strlen($encrypted1));
        $encrypted2 = $encrypted1 ^ $xorKey;
        
        // Katman 3: ROT13 + Base64
        $encrypted3 = base64_encode(str_rot13($encrypted2));
        
        return [
            'data' => $encrypted3,
            'xor_key' => base64_encode($xorKey),
            'iv' => base64_encode($this->iv)
        ];
    }
    
    /**
     * Veriyi encode eder
     */
    private function encodeData($data) {
        $json = json_encode($data);
        $compressed = gzcompress($json, 9);
        $encoded = base64_encode($compressed);
        
        return $encoded;
    }
    
    /**
     * Anti-debugging ve anti-tampering koruması ekler
     */
    private function addProtection($data) {
        $protection = $this->generateProtectionCode();
        
        return "<?php\n" . $protection . "\n" . $this->generateDecryptionCode($data);
    }
    
    /**
     * Anti-debugging koruma kodu oluşturur
     */
    private function generateProtectionCode() {
        return '
        // Anti-debugging ve anti-tampering koruması
        if (function_exists("xdebug_is_enabled") && xdebug_is_enabled()) {
            exit("Access Denied");
        }
        
        if (isset($_SERVER["HTTP_X_FORWARDED_FOR"]) || isset($_SERVER["HTTP_X_REAL_IP"])) {
            exit("Access Denied");
        }
        
        // Zaman kontrolü
        $startTime = microtime(true);
        register_shutdown_function(function() use ($startTime) {
            if (microtime(true) - $startTime > 30) {
                exit("Timeout");
            }
        });
        
        // Memory limit kontrolü
        if (memory_get_usage() > 50 * 1024 * 1024) {
            exit("Memory Limit Exceeded");
        }
        ';
    }
    
    /**
     * Şifre çözme kodu oluşturur
     */
    private function generateDecryptionCode($encryptedData) {
        $decryptionCode = '
        $encryptedData = "' . $encryptedData . '";
        $key = "' . base64_encode($this->encryptionKey) . '";
        
        try {
            // Veriyi decode et
            $compressed = base64_decode($encryptedData);
            $json = gzuncompress($compressed);
            $data = json_decode($json, true);
            
            // Çoklu katman şifre çözme
            $encrypted3 = $data["data"];
            $encrypted2 = str_rot13(base64_decode($encrypted3));
            $xorKey = base64_decode($data["xor_key"]);
            $encrypted1 = $encrypted2 ^ $xorKey;
            $iv = base64_decode($data["iv"]);
            
            // AES şifre çözme
            $decrypted = openssl_decrypt($encrypted1, "' . $this->cipher . '", base64_decode($key), 0, $iv);
            
            if ($decrypted === false) {
                exit("Decryption Failed");
            }
            
            // Kodu çalıştır
            eval("?>" . $decrypted);
            
        } catch (Exception $e) {
            exit("Execution Error");
        }
        ';
        
        return $decryptionCode;
    }
    
    /**
     * Rastgele isim oluşturur
     */
    private function generateRandomName() {
        $chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ';
        $name = '';
        $length = rand(8, 15);
        
        for ($i = 0; $i < $length; $i++) {
            $name .= $chars[rand(0, strlen($chars) - 1)];
        }
        
        return $name;
    }
    
    /**
     * Şifrelenmiş kodu dosyaya kaydeder
     */
    public function saveEncryptedCode($encryptedCode, $filename) {
        $content = $encryptedCode;
        
        // Dosya başına ek koruma ekle
        $header = '<?php
        // Bu dosya korunmaktadır
        if (!defined("ALLOWED_ACCESS")) {
            http_response_code(403);
            exit("Forbidden");
        }
        define("ALLOWED_ACCESS", true);
        ';
        
        file_put_contents($filename, $header . "\n" . $content);
        
        // Dosya izinlerini ayarla
        chmod($filename, 0644);
        
        return true;
    }
    
    /**
     * Şifrelenmiş kodu çalıştırmak için loader oluşturur
     */
    public function createLoader($encryptedFilename, $loaderFilename) {
        $loaderCode = '<?php
        define("ALLOWED_ACCESS", true);
        
        // Güvenlik kontrolleri
        if (!isset($_SERVER["HTTP_HOST"]) || empty($_SERVER["HTTP_HOST"])) {
            exit("Invalid Request");
        }
        
        // IP kontrolü (isteğe bağlı)
        $allowedIPs = ["127.0.0.1", "::1"];
        if (!in_array($_SERVER["REMOTE_ADDR"], $allowedIPs)) {
            // exit("Access Denied");
        }
        
        // Dosyayı dahil et
        include_once "' . $encryptedFilename . '";
        ';
        
        file_put_contents($loaderFilename, $loaderCode);
        chmod($loaderFilename, 0644);
        
        return true;
    }
}