"""
SQLMap Multi-Method Installer
Provides multiple ways to install/setup SQLMap
"""
import os
import sys
import logging
import subprocess
import requests
import zipfile
import tempfile
import shutil

logger = logging.getLogger(__name__)

class SQLMapInstaller:
    """Multiple methods to install SQLMap"""
    
    def __init__(self):
        # Get writable directory first
        self.work_dir = self._get_writable_directory()
        self.sqlmap_dir = os.path.join(self.work_dir, "sqlmap")
        self.sqlmap_script = os.path.join(self.sqlmap_dir, "sqlmap.py")
        self.assets_sqlmap = None
        
        logger.info(f"📁 Work directory: {self.work_dir}")
        logger.info(f"📁 SQLMap will be at: {self.sqlmap_dir}")
        
        # Try to get Android assets path
        try:
            from com.chaquo.python import Python
            python_platform = Python.getPlatform()
            assets_dir = python_platform.getApplication().getAssets()
            self.has_android_assets = True
            logger.info("✅ Android assets available")
        except:
            self.has_android_assets = False
            logger.info("ℹ️ Not running on Android or assets not available")
    
    def _get_writable_directory(self):
        """Get writable directory based on platform"""
        try:
            # Try Android Chaquopy
            from com.chaquo.python import Python
            python_platform = Python.getPlatform()
            files_dir = python_platform.getApplication().getFilesDir().getPath()
            logger.info(f"✅ Android files directory: {files_dir}")
            return files_dir
        except ImportError:
            # Not on Android, use current directory
            current_dir = os.getcwd()
            logger.info(f"ℹ️ Using current directory: {current_dir}")
            return current_dir
        
    def install_all_methods(self):
        """Try all installation methods until one succeeds"""
        methods = [
            ("Method 0: From Assets (Offline)", self.install_from_assets),
            ("Method 1: Direct GitHub ZIP", self.install_from_github_zip),
            ("Method 2: Alternative GitHub URL", self.install_from_codeload),
            ("Method 3: Git Clone", self.install_from_git),
            ("Method 4: Manual GitHub API", self.install_from_github_api),
            ("Method 5: Create Minimal SQLMap", self.create_minimal_sqlmap),
        ]
        
        results = []
        
        for method_name, install_func in methods:
            logger.info(f"\n{'='*60}")
            logger.info(f"Trying: {method_name}")
            logger.info(f"{'='*60}")
            
            try:
                result = install_func()
                results.append({
                    'method': method_name,
                    'success': result.get('status') == 'success',
                    'message': result.get('message', ''),
                    'path': result.get('path', '')
                })
                
                if result.get('status') == 'success':
                    logger.info(f"✅ {method_name} - SUCCESS!")
                    return result
                else:
                    logger.warning(f"❌ {method_name} - FAILED: {result.get('message')}")
                    
            except Exception as e:
                logger.error(f"❌ {method_name} - EXCEPTION: {str(e)}")
                results.append({
                    'method': method_name,
                    'success': False,
                    'message': str(e),
                    'path': ''
                })
        
        # All methods failed
        return {
            'status': 'error',
            'message': 'All installation methods failed',
            'attempts': results
        }
    
    def install_from_assets(self):
        """Method 0: Load SQLMap from Android assets (Offline)"""
        try:
            logger.info("Checking for SQLMap in assets...")
            
            if not self.has_android_assets:
                return {
                    'status': 'error',
                    'message': 'Not running on Android or assets not available'
                }
            
            # Check if sqlmap is in assets
            try:
                from com.chaquo.python import Python
                python_platform = Python.getPlatform()
                context = python_platform.getApplication()
                assets = context.getAssets()
                
                # Try to list assets
                try:
                    assets_list = assets.list("")
                    logger.info(f"Available assets: {list(assets_list)}")
                    
                    if "sqlmap" not in assets_list:
                        return {
                            'status': 'error',
                            'message': 'SQLMap not found in assets. Please add sqlmap folder to app/src/main/assets/'
                        }
                except Exception as e:
                    logger.error(f"Error listing assets: {e}")
                    return {
                        'status': 'error',
                        'message': f'Error accessing assets: {str(e)}'
                    }
                
                # Copy from assets to files directory
                files_dir = context.getFilesDir().getPath()
                target_dir = os.path.join(files_dir, "sqlmap")
                
                logger.info(f"Copying SQLMap from assets to: {target_dir}")
                
                # Remove existing directory
                if os.path.exists(target_dir):
                    shutil.rmtree(target_dir)
                
                # Create target directory
                os.makedirs(target_dir, exist_ok=True)
                
                # Copy files from assets
                self._copy_assets_recursive("sqlmap", target_dir, assets)
                
                # Verify
                sqlmap_py = os.path.join(target_dir, "sqlmap.py")
                if os.path.exists(sqlmap_py):
                    logger.info(f"✅ SQLMap loaded from assets: {sqlmap_py}")
                    
                    # Update instance variables
                    self.sqlmap_dir = target_dir
                    self.sqlmap_script = sqlmap_py
                    
                    return {
                        'status': 'success',
                        'message': 'Loaded from assets (offline)',
                        'path': sqlmap_py
                    }
                else:
                    return {
                        'status': 'error',
                        'message': 'sqlmap.py not found after copying from assets'
                    }
                    
            except ImportError:
                return {
                    'status': 'error',
                    'message': 'Chaquopy not available'
                }
                
        except Exception as e:
            logger.error(f"Assets loading error: {e}", exc_info=True)
            return {
                'status': 'error',
                'message': f"Assets loading failed: {str(e)}"
            }
    
    def _copy_assets_recursive(self, asset_path, target_path, assets):
        """Recursively copy assets"""
        try:
            import java.io.InputStream as InputStream
            import java.io.FileOutputStream as FileOutputStream
            
            # List items in this path
            items = assets.list(asset_path)
            
            if items is None or len(items) == 0:
                # This is a file, copy it
                input_stream = assets.open(asset_path)
                
                # Create parent directories
                os.makedirs(os.path.dirname(target_path), exist_ok=True)
                
                # Copy file
                output_stream = FileOutputStream(target_path)
                buffer = [0] * 1024
                bytes_read = input_stream.read(buffer)
                while bytes_read != -1:
                    output_stream.write(buffer, 0, bytes_read)
                    bytes_read = input_stream.read(buffer)
                
                input_stream.close()
                output_stream.close()
            else:
                # This is a directory, recurse
                os.makedirs(target_path, exist_ok=True)
                for item in items:
                    self._copy_assets_recursive(
                        os.path.join(asset_path, item),
                        os.path.join(target_path, item),
                        assets
                    )
                    
        except Exception as e:
            logger.error(f"Error copying {asset_path}: {e}")
    
    def install_from_github_zip(self):
        """Method 1: Direct GitHub ZIP download"""
        try:
            url = "https://github.com/sqlmapproject/sqlmap/archive/refs/heads/master.zip"
            logger.info(f"Downloading from: {url}")
            
            response = requests.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            return self._extract_and_setup(response, "master.zip")
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"GitHub ZIP download failed: {str(e)}"
            }
    
    def install_from_codeload(self):
        """Method 2: Alternative codeload.github.com"""
        try:
            url = "https://codeload.github.com/sqlmapproject/sqlmap/zip/refs/heads/master"
            logger.info(f"Downloading from: {url}")
            
            response = requests.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            return self._extract_and_setup(response, "codeload.zip")
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Codeload download failed: {str(e)}"
            }
    
    def install_from_git(self):
        """Method 3: Git clone"""
        try:
            logger.info("Trying git clone...")
            
            # Remove existing directory
            if os.path.exists(self.sqlmap_dir):
                shutil.rmtree(self.sqlmap_dir)
            
            # Try git clone
            result = subprocess.run(
                ['git', 'clone', 'https://github.com/sqlmapproject/sqlmap.git', self.sqlmap_dir],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0 and os.path.exists(self.sqlmap_script):
                logger.info("✅ Git clone successful")
                return {
                    'status': 'success',
                    'message': 'Installed via git clone',
                    'path': os.path.abspath(self.sqlmap_script)
                }
            else:
                return {
                    'status': 'error',
                    'message': f"Git clone failed: {result.stderr}"
                }
                
        except FileNotFoundError:
            return {
                'status': 'error',
                'message': 'Git not available'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Git clone error: {str(e)}"
            }
    
    def install_from_github_api(self):
        """Method 4: Using GitHub API to get download link"""
        try:
            logger.info("Fetching from GitHub API...")
            
            # Get release info
            api_url = "https://api.github.com/repos/sqlmapproject/sqlmap/releases/latest"
            response = requests.get(api_url, timeout=30)
            response.raise_for_status()
            
            release_info = response.json()
            
            # Get zipball URL
            zipball_url = release_info.get('zipball_url')
            if not zipball_url:
                # Use tarball as alternative
                zipball_url = release_info.get('tarball_url')
            
            if not zipball_url:
                return {
                    'status': 'error',
                    'message': 'No download URL found in release'
                }
            
            logger.info(f"Downloading from: {zipball_url}")
            download_response = requests.get(zipball_url, timeout=60, stream=True)
            download_response.raise_for_status()
            
            return self._extract_and_setup(download_response, "api.zip")
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"GitHub API method failed: {str(e)}"
            }
    
    def create_minimal_sqlmap(self):
        """Method 5: Create a minimal SQLMap stub for testing"""
        try:
            logger.info(f"Creating minimal SQLMap stub at: {self.sqlmap_dir}")
            
            # Create directory in writable location
            os.makedirs(self.sqlmap_dir, exist_ok=True)
            logger.info(f"✅ Directory created: {self.sqlmap_dir}")
            
            # Create a minimal sqlmap.py
            stub_content = '''#!/usr/bin/env python
"""
Minimal SQLMap Stub - For Testing Only
This is a placeholder to test the execution system
"""
import sys
import argparse

def main():
    parser = argparse.ArgumentParser(description='SQLMap Stub')
    parser.add_argument('-u', '--url', help='Target URL')
    parser.add_argument('--batch', action='store_true', help='Never ask for user input')
    parser.add_argument('--dbs', action='store_true', help='Enumerate DBMS databases')
    parser.add_argument('--tables', action='store_true', help='Enumerate DBMS tables')
    parser.add_argument('--columns', action='store_true', help='Enumerate DBMS columns')
    parser.add_argument('--dump', action='store_true', help='Dump data')
    parser.add_argument('-D', '--database', help='DBMS database to enumerate')
    parser.add_argument('-T', '--table', help='DBMS table to enumerate')
    parser.add_argument('-C', '--columns', dest='column', help='DBMS columns to enumerate')
    parser.add_argument('--level', type=int, help='Level of tests')
    parser.add_argument('--risk', type=int, help='Risk of tests')
    parser.add_argument('--threads', type=int, help='Max number of concurrent threads')
    
    args = parser.parse_args()
    
    print("[*] SQLMap Stub v1.0")
    print(f"[*] Target URL: {args.url}")
    print("[*] This is a testing stub - not real SQLMap")
    print("[!] WARNING: This is a placeholder for testing the execution system")
    print("[!] For real SQL injection testing, install the full SQLMap")
    
    if args.dbs:
        print("[*] Available databases:")
        print("[*] information_schema")
        print("[*] test_db")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
'''
            
            with open(self.sqlmap_script, 'w') as f:
                f.write(stub_content)
            
            # Make executable
            os.chmod(self.sqlmap_script, 0o755)
            
            logger.info("✅ Minimal SQLMap stub created")
            
            return {
                'status': 'success',
                'message': 'Created minimal SQLMap stub (testing only)',
                'path': os.path.abspath(self.sqlmap_script),
                'warning': 'This is a stub for testing - not real SQLMap'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Failed to create stub: {str(e)}"
            }
    
    def _extract_and_setup(self, response, filename):
        """Common extraction and setup logic"""
        try:
            # Save to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', mode='wb') as temp_file:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        temp_file.write(chunk)
                temp_zip_path = temp_file.name
            
            logger.info(f"Downloaded to: {temp_zip_path}")
            
            # Remove existing directory
            if os.path.exists(self.sqlmap_dir):
                shutil.rmtree(self.sqlmap_dir)
                logger.info(f"Removed existing directory: {self.sqlmap_dir}")
            
            # Extract to writable directory
            logger.info(f"Extracting to: {self.work_dir}")
            
            # Change to writable directory
            original_dir = os.getcwd()
            try:
                os.chdir(self.work_dir)
                logger.info(f"Changed to directory: {os.getcwd()}")
                
                with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
                    zip_ref.extractall()
                
                # Find and rename extracted folder
                logger.info("Looking for extracted folder...")
                for item in os.listdir('.'):
                    if item.startswith('sqlmap-') and os.path.isdir(item):
                        logger.info(f"Found: {item}, renaming to sqlmap")
                        os.rename(item, 'sqlmap')
                        break
                
                # Verify
                if os.path.exists('sqlmap/sqlmap.py'):
                    full_path = os.path.abspath('sqlmap/sqlmap.py')
                    logger.info(f"✅ SQLMap installed at: {full_path}")
                    
                    return {
                        'status': 'success',
                        'message': f'Installed from {filename}',
                        'path': full_path
                    }
                else:
                    return {
                        'status': 'error',
                        'message': 'sqlmap.py not found after extraction'
                    }
                    
            finally:
                # Change back
                os.chdir(original_dir)
                logger.info(f"Changed back to: {os.getcwd()}")
            
            # Clean up
            os.unlink(temp_zip_path)
                
        except Exception as e:
            logger.error(f"Extraction error: {e}", exc_info=True)
            return {
                'status': 'error',
                'message': f"Extraction failed: {str(e)}"
            }
    
    def get_status(self):
        """Check if SQLMap is installed"""
        if os.path.exists(self.sqlmap_script):
            return {
                'installed': True,
                'path': os.path.abspath(self.sqlmap_script)
            }
        else:
            return {
                'installed': False,
                'path': None
            }
