<?php
/**
 * Loader Yapılandırma Dosyası
 * Bu dosya güvenli loader sisteminin ayarlarını içerir
 */

return [
    // Şifreleme anahtarı (opsiyonel)
    'encryption_key' => null,
    
    // İzin verilen domainler
    'allowed_domains' => [
        'localhost',
        '127.0.0.1',
        '::1',
        'yourdomain.com',
        'www.yourdomain.com'
    ],
    
    // Maksimum çalışma süresi (saniye)
    'max_execution_time' => 30,
    
    // Bellek limiti
    'memory_limit' => '128M',
    
    // Güvenlik ayarları
    'security' => [
        // Anti-debugging aktif mi?
        'anti_debugging' => true,
        
        // IP kontrolü aktif mi?
        'ip_check' => false,
        
        // Dosya boyut limiti (MB)
        'max_file_size' => 10,
        
        // Maksimum bellek kullanımı (MB)
        'max_memory_usage' => 100,
        
        // Tehlikeli fonksiyonları devre dışı bırak
        'disable_dangerous_functions' => true
    ],
    
    // Log ayarları
    'logging' => [
        'enabled' => true,
        'log_file' => './logs/security.log',
        'log_level' => 'INFO' // DEBUG, INFO, WARNING, ERROR
    ],
    
    // Cache ayarları
    'cache' => [
        'enabled' => false,
        'cache_dir' => './cache/',
        'ttl' => 3600 // 1 saat
    ]
];