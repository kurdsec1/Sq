<?php
/**
 * Örnek PHP Dosyası - Şifrelenecek
 * Bu dosya şifreleme sisteminin test edilmesi için kullanılacak
 */

class UserManager {
    private $users = [];
    private $dbConnection;
    
    public function __construct($dbConfig) {
        $this->dbConnection = $this->connectDatabase($dbConfig);
    }
    
    private function connectDatabase($config) {
        // Veritabanı bağlantısı simülasyonu
        return [
            'host' => $config['host'],
            'username' => $config['username'],
            'password' => $config['password'],
            'database' => $config['database']
        ];
    }
    
    public function addUser($userData) {
        $userId = $this->generateUserId();
        $userData['id'] = $userId;
        $userData['created_at'] = date('Y-m-d H:i:s');
        
        $this->users[$userId] = $userData;
        
        return $this->saveUser($userData);
    }
    
    private function generateUserId() {
        return 'user_' . uniqid() . '_' . mt_rand(1000, 9999);
    }
    
    private function saveUser($userData) {
        // Veritabanına kaydetme simülasyonu
        $sql = "INSERT INTO users (id, name, email, created_at) VALUES (?, ?, ?, ?)";
        
        // Gerçek uygulamada PDO kullanılır
        return [
            'success' => true,
            'user_id' => $userData['id'],
            'message' => 'User created successfully'
        ];
    }
    
    public function getUser($userId) {
        if (isset($this->users[$userId])) {
            return $this->users[$userId];
        }
        
        return null;
    }
    
    public function getAllUsers() {
        return $this->users;
    }
    
    public function updateUser($userId, $newData) {
        if (isset($this->users[$userId])) {
            $this->users[$userId] = array_merge($this->users[$userId], $newData);
            $this->users[$userId]['updated_at'] = date('Y-m-d H:i:s');
            
            return [
                'success' => true,
                'message' => 'User updated successfully'
            ];
        }
        
        return [
            'success' => false,
            'message' => 'User not found'
        ];
    }
    
    public function deleteUser($userId) {
        if (isset($this->users[$userId])) {
            unset($this->users[$userId]);
            
            return [
                'success' => true,
                'message' => 'User deleted successfully'
            ];
        }
        
        return [
            'success' => false,
            'message' => 'User not found'
        ];
    }
}

// Veritabanı yapılandırması
$dbConfig = [
    'host' => 'localhost',
    'username' => 'root',
    'password' => 'secretpassword123',
    'database' => 'myapp_db'
];

// UserManager'ı başlat
$userManager = new UserManager($dbConfig);

// Örnek kullanım
$newUser = [
    'name' => 'Ahmet Yılmaz',
    'email' => 'ahmet@example.com',
    'age' => 30,
    'city' => 'İstanbul'
];

$result = $userManager->addUser($newUser);

if ($result['success']) {
    echo "Kullanıcı başarıyla eklendi!\n";
    echo "Kullanıcı ID: " . $result['user_id'] . "\n";
    
    // Kullanıcıyı getir
    $user = $userManager->getUser($result['user_id']);
    echo "Kullanıcı bilgileri:\n";
    print_r($user);
} else {
    echo "Hata: " . $result['message'] . "\n";
}

// Tüm kullanıcıları listele
$allUsers = $userManager->getAllUsers();
echo "\nToplam kullanıcı sayısı: " . count($allUsers) . "\n";

// Kullanıcı güncelleme örneği
if (!empty($allUsers)) {
    $firstUserId = array_keys($allUsers)[0];
    $updateResult = $userManager->updateUser($firstUserId, [
        'age' => 31,
        'city' => 'Ankara'
    ]);
    
    echo "Güncelleme sonucu: " . $updateResult['message'] . "\n";
}

// Güvenlik fonksiyonu
function validateEmail($email) {
    return filter_var($email, FILTER_VALIDATE_EMAIL) !== false;
}

function sanitizeInput($input) {
    return htmlspecialchars(strip_tags(trim($input)), ENT_QUOTES, 'UTF-8');
}

// API endpoint simülasyonu
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $input = json_decode(file_get_contents('php://input'), true);
    
    if (isset($input['action'])) {
        switch ($input['action']) {
            case 'add_user':
                if (validateEmail($input['email'])) {
                    $userData = [
                        'name' => sanitizeInput($input['name']),
                        'email' => $input['email'],
                        'age' => (int)$input['age'],
                        'city' => sanitizeInput($input['city'])
                    ];
                    
                    $result = $userManager->addUser($userData);
                    echo json_encode($result);
                } else {
                    echo json_encode(['success' => false, 'message' => 'Invalid email']);
                }
                break;
                
            case 'get_user':
                $user = $userManager->getUser($input['user_id']);
                echo json_encode($user);
                break;
                
            default:
                echo json_encode(['success' => false, 'message' => 'Unknown action']);
        }
    }
}