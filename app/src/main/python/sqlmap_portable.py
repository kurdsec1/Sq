#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SQLMAP Portable Launcher
Tek dosyadan sqlmap'i çalıştırmak için kullanın.

Kullanım:
    python3 sqlmap_portable.py -u <URL> [sqlmap opsiyonları]
    
Not: Bu script sqlmap dizinine ihtiyaç duyar.
     sqlmap dizini bu scriptle aynı konumda olmalıdır.
"""

import sys
import os
from pathlib import Path

def main():
    # Script'in bulunduğu dizin
    script_dir = Path(__file__).parent.absolute()
    sqlmap_dir = script_dir / 'sqlmap'
    
    # Sqlmap dizinini kontrol et
    if not sqlmap_dir.exists():
        print("[!] HATA: 'sqlmap' dizini bulunamadı!")
        print(f"[!] Beklenen konum: {sqlmap_dir}")
        print()
        print("[*] Çözüm:")
        print("    1. sqlmap dizinini bu script ile aynı dizine koyun")
        print("    2. Veya tam sqlmap projesini GitHub'dan indirin:")
        print("       git clone https://github.com/sqlmapproject/sqlmap.git")
        sys.exit(1)
    
    # Sqlmap'i PATH'e ekle
    sys.path.insert(0, str(sqlmap_dir))
    
    # Çalışma dizinini değiştir
    original_dir = os.getcwd()
    os.chdir(str(sqlmap_dir))
    
    try:
        # Sqlmap'i çalıştır
        sqlmap_file = sqlmap_dir / 'sqlmap.py'
        
        with open(sqlmap_file, 'r', encoding='utf-8') as f:
            code = f.read()
        
        # Sqlmap'i çalıştır
        exec(code, {
            '__name__': '__main__',
            '__file__': str(sqlmap_file)
        })
        
    except KeyboardInterrupt:
        print("\n[!] Kullanıcı tarafından durduruldu")
        sys.exit(0)
    except Exception as e:
        print(f"\n[!] Hata: {e}")
        sys.exit(1)
    finally:
        os.chdir(original_dir)

if __name__ == "__main__":
    main()
