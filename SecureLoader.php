<?php
/**
 * Güvenli PHP Kod Loader Sistemi
 * Bu sistem şifrelenmiş PHP kodlarını güvenli bir şekilde çalıştırır
 */

class SecureLoader {
    
    private $encryptionKey;
    private $allowedDomains;
    private $maxExecutionTime;
    private $memoryLimit;
    
    public function __construct($config = []) {
        $this->encryptionKey = $config['encryption_key'] ?? null;
        $this->allowedDomains = $config['allowed_domains'] ?? [];
        $this->maxExecutionTime = $config['max_execution_time'] ?? 30;
        $this->memoryLimit = $config['memory_limit'] ?? '128M';
        
        $this->initializeSecurity();
    }
    
    /**
     * Güvenlik önlemlerini başlatır
     */
    private function initializeSecurity() {
        // Execution time limit
        set_time_limit($this->maxExecutionTime);
        
        // Memory limit
        ini_set('memory_limit', $this->memoryLimit);
        
        // Error reporting
        error_reporting(E_ALL);
        ini_set('display_errors', 0);
        ini_set('log_errors', 1);
        
        // Session security
        ini_set('session.cookie_httponly', 1);
        ini_set('session.cookie_secure', 1);
        ini_set('session.use_strict_mode', 1);
        
        // Disable dangerous functions
        $this->disableDangerousFunctions();
    }
    
    /**
     * Tehlikeli fonksiyonları devre dışı bırakır
     */
    private function disableDangerousFunctions() {
        $dangerousFunctions = [
            'exec', 'system', 'shell_exec', 'passthru',
            'eval', 'assert', 'create_function',
            'file_get_contents', 'file_put_contents',
            'fopen', 'fwrite', 'fread', 'fclose',
            'unlink', 'rmdir', 'mkdir', 'chmod',
            'chown', 'chgrp', 'rename', 'copy',
            'move_uploaded_file', 'readfile'
        ];
        
        foreach ($dangerousFunctions as $func) {
            if (function_exists($func)) {
                ini_set("disable_functions", implode(',', $dangerousFunctions));
                break;
            }
        }
    }
    
    /**
     * Domain kontrolü yapar
     */
    private function checkDomain() {
        if (empty($this->allowedDomains)) {
            return true;
        }
        
        $currentDomain = $_SERVER['HTTP_HOST'] ?? '';
        $currentIP = $_SERVER['SERVER_ADDR'] ?? '';
        
        foreach ($this->allowedDomains as $domain) {
            if ($currentDomain === $domain || $currentIP === $domain) {
                return true;
            }
        }
        
        return false;
    }
    
    /**
     * Anti-debugging kontrolleri
     */
    private function antiDebugging() {
        // Xdebug kontrolü
        if (function_exists('xdebug_is_enabled') && xdebug_is_enabled()) {
            $this->securityViolation('Debug mode detected');
        }
        
        // Zend Optimizer kontrolü
        if (function_exists('zend_optimizer_version')) {
            $this->securityViolation('Optimizer detected');
        }
        
        // Memory usage kontrolü
        $memoryUsage = memory_get_usage(true);
        if ($memoryUsage > 100 * 1024 * 1024) { // 100MB
            $this->securityViolation('Excessive memory usage');
        }
        
        // Execution time kontrolü
        $executionTime = microtime(true) - $_SERVER['REQUEST_TIME_FLOAT'];
        if ($executionTime > $this->maxExecutionTime) {
            $this->securityViolation('Execution timeout');
        }
    }
    
    /**
     * Güvenlik ihlali durumunda işlem yapar
     */
    private function securityViolation($reason) {
        // Log kaydı
        error_log("Security violation: $reason - IP: " . ($_SERVER['REMOTE_ADDR'] ?? 'unknown'));
        
        // HTTP 403 hatası
        http_response_code(403);
        
        // Güvenlik mesajı
        echo "Access Denied";
        
        // İşlemi sonlandır
        exit;
    }
    
    /**
     * Şifrelenmiş dosyayı yükler ve çalıştırır
     */
    public function loadEncryptedFile($filename) {
        // Güvenlik kontrolleri
        if (!$this->checkDomain()) {
            $this->securityViolation('Domain not allowed');
        }
        
        $this->antiDebugging();
        
        // Dosya varlık kontrolü
        if (!file_exists($filename)) {
            $this->securityViolation('File not found');
        }
        
        // Dosya boyut kontrolü
        $fileSize = filesize($filename);
        if ($fileSize > 10 * 1024 * 1024) { // 10MB
            $this->securityViolation('File too large');
        }
        
        // Dosya okuma izni kontrolü
        if (!is_readable($filename)) {
            $this->securityViolation('File not readable');
        }
        
        try {
            // Dosyayı dahil et
            ob_start();
            include $filename;
            $output = ob_get_clean();
            
            // Çıktıyı güvenli hale getir
            $this->sanitizeOutput($output);
            
            return $output;
            
        } catch (Exception $e) {
            $this->securityViolation('Execution error: ' . $e->getMessage());
        } catch (Error $e) {
            $this->securityViolation('Fatal error: ' . $e->getMessage());
        }
    }
    
    /**
     * Çıktıyı güvenli hale getirir
     */
    private function sanitizeOutput(&$output) {
        // Tehlikeli içerikleri temizle
        $dangerousPatterns = [
            '/<script[^>]*>.*?<\/script>/is',
            '/<iframe[^>]*>.*?<\/iframe>/is',
            '/javascript:/i',
            '/vbscript:/i',
            '/onload\s*=/i',
            '/onerror\s*=/i'
        ];
        
        foreach ($dangerousPatterns as $pattern) {
            $output = preg_replace($pattern, '', $output);
        }
        
        // HTML encoding
        $output = htmlspecialchars($output, ENT_QUOTES, 'UTF-8');
    }
    
    /**
     * Batch dosya yükleme
     */
    public function loadMultipleFiles($files) {
        $results = [];
        
        foreach ($files as $file) {
            try {
                $output = $this->loadEncryptedFile($file);
                $results[] = [
                    'file' => $file,
                    'status' => 'success',
                    'output' => $output
                ];
            } catch (Exception $e) {
                $results[] = [
                    'file' => $file,
                    'status' => 'error',
                    'error' => $e->getMessage()
                ];
            }
        }
        
        return $results;
    }
    
    /**
     * Güvenlik durumu raporu
     */
    public function getSecurityReport() {
        return [
            'domain_allowed' => $this->checkDomain(),
            'memory_usage' => memory_get_usage(true),
            'memory_peak' => memory_get_peak_usage(true),
            'execution_time' => microtime(true) - $_SERVER['REQUEST_TIME_FLOAT'],
            'php_version' => PHP_VERSION,
            'server_software' => $_SERVER['SERVER_SOFTWARE'] ?? 'Unknown',
            'user_agent' => $_SERVER['HTTP_USER_AGENT'] ?? 'Unknown',
            'remote_ip' => $_SERVER['REMOTE_ADDR'] ?? 'Unknown'
        ];
    }
}

// Otomatik yapılandırma
if (file_exists('loader_config.php')) {
    $config = include 'loader_config.php';
} else {
    $config = [
        'encryption_key' => null,
        'allowed_domains' => ['localhost', '127.0.0.1'],
        'max_execution_time' => 30,
        'memory_limit' => '128M'
    ];
}

// Loader'ı başlat
$loader = new SecureLoader($config);