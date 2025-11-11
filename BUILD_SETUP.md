# SQLMap Build-Time Setup

## Sorun
Tüm subprocess yöntemleri Android'de başarısız oluyor. SQLMap'i subprocess ile çalıştırmak yerine **direkt Python modülü** olarak çalıştırmalıyız.

## Çözüm

### 1. Build Sırasında SQLMap İndirme

**build.gradle** dosyasına eklenecek:

```gradle
task downloadSQLMap {
    description 'Download SQLMap from GitHub'
    def sqlmapDir = file('src/main/assets/sqlmap')
    
    doLast {
        if (!sqlmapDir.exists()) {
            println "Downloading SQLMap..."
            
            def zipFile = file('sqlmap.zip')
            
            // Download
            new URL('https://github.com/sqlmapproject/sqlmap/archive/refs/heads/master.zip')
                .withInputStream { input ->
                    zipFile.withOutputStream { output ->
                        output << input
                    }
                }
            
            // Extract
            copy {
                from zipTree(zipFile)
                into file('src/main/assets/')
            }
            
            // Rename
            file('src/main/assets/sqlmap-master').renameTo(sqlmapDir)
            
            // Clean up
            zipFile.delete()
            
            println "✅ SQLMap downloaded to assets"
        } else {
            println "✅ SQLMap already exists in assets"
        }
    }
}

// Run before build
preBuild.dependsOn downloadSQLMap
```

### 2. SQLMap'i Internal Storage'a Kopyalama

**Python kodu (ilk çalıştırmada):**

```python
def setup_sqlmap_from_assets():
    """Copy SQLMap from assets to internal storage"""
    from com.chaquo.python import Python
    
    context = Python.getPlatform().getApplication()
    assets = context.getAssets()
    files_dir = context.getFilesDir().getPath()
    
    sqlmap_internal = os.path.join(files_dir, 'sqlmap')
    
    if not os.path.exists(sqlmap_internal):
        print("Copying SQLMap from assets...")
        copy_assets_recursive('sqlmap', sqlmap_internal, assets)
        print("✅ SQLMap ready")
    
    return sqlmap_internal
```

### 3. SQLMap'i Direct Import İle Çalıştırma

**subprocess YOK, importlib kullan:**

```python
import sys
import importlib.util

def run_sqlmap_direct(sqlmap_dir, args):
    """Run SQLMap as Python module - NO subprocess"""
    
    # Add to path
    sys.path.insert(0, sqlmap_dir)
    
    # Import sqlmap
    spec = importlib.util.spec_from_file_location(
        "sqlmap", 
        os.path.join(sqlmap_dir, "sqlmap.py")
    )
    sqlmap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sqlmap_module)
    
    # Set arguments
    sys.argv = ['sqlmap.py'] + args
    
    # Run main
    sqlmap_module.main()
```

## Avantajlar

✅ Build sırasında SQLMap indirilir (manuel değil)
✅ APK'ya dahil edilir (internet gerekmez)
✅ subprocess kullanılmaz (Android uyumlu)
✅ Direct Python import (en hızlı)
✅ Exit code hataları yok

## Kurulum

1. build.gradle'ı güncelle
2. Gradle sync
3. Build APK
4. SQLMap otomatik indirilir ve APK'ya eklenir
