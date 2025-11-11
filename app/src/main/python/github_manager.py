"""
GitHub Manager for SQLMap Updates
Handles downloading and updating SQLMap from GitHub
"""
import os
import requests
import zipfile
import tempfile
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class GitHubManager:
    """Manages SQLMap updates from GitHub"""
    
    def __init__(self):
        self.sqlmap_repo = "sqlmapproject/sqlmap"
        self.github_api_base = "https://api.github.com"
        self.download_base = "https://github.com"
        self.local_sqlmap_path = None
        
        # Get writable directory for Android
        self.work_dir = self._get_writable_directory()
        self.version_file = os.path.join(self.work_dir, "sqlmap_version.json")
        
        logger.info(f"Work directory: {self.work_dir}")
    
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
        
    def check_for_updates(self):
        """Check if SQLMap updates are available"""
        try:
            # Get latest release info from GitHub API
            url = f"{self.github_api_base}/repos/{self.sqlmap_repo}/releases/latest"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                release_info = response.json()
                latest_version = release_info.get('tag_name', 'unknown')
                
                # Compare with local version
                current_version = self.get_current_version()
                
                return {
                    'status': 'success',
                    'latest_version': latest_version,
                    'current_version': current_version,
                    'update_available': latest_version != current_version,
                    'release_url': release_info.get('html_url'),
                    'published_at': release_info.get('published_at')
                }
            else:
                return {
                    'status': 'error',
                    'message': f"GitHub API request failed: {response.status_code}"
                }
                
        except Exception as e:
            logger.error(f"Error checking for updates: {e}")
            return {
                'status': 'error',
                'message': f"Error checking for updates: {str(e)}"
            }
    
    def get_current_version(self):
        """Get currently installed SQLMap version"""
        try:
            if os.path.exists(self.version_file):
                with open(self.version_file, 'r') as f:
                    version_data = json.load(f)
                    return version_data.get('version', 'unknown')
            else:
                return 'not_installed'
        except Exception as e:
            logger.error(f"Error reading version file: {e}")
            return 'unknown'
    
    def download_sqlmap(self, progress_callback=None):
        """Download and install SQLMap from GitHub"""
        try:
            logger.info("📥 Starting SQLMap download...")
            
            # Try direct download first
            download_url = f"{self.download_base}/{self.sqlmap_repo}/archive/refs/heads/master.zip"
            
            logger.info(f"Download URL: {download_url}")
            
            if progress_callback:
                progress_callback(10, "Downloading SQLMap...")
            
            # Download the ZIP file with better error handling
            try:
                download_response = requests.get(download_url, stream=True, timeout=60)
                download_response.raise_for_status()
            except requests.exceptions.RequestException as e:
                logger.error(f"Download request failed: {e}")
                # Try alternative URL
                download_url = f"https://codeload.github.com/{self.sqlmap_repo}/zip/refs/heads/master"
                logger.info(f"Trying alternative URL: {download_url}")
                download_response = requests.get(download_url, stream=True, timeout=60)
                download_response.raise_for_status()
            
            # Save to temporary file
            temp_zip_path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', mode='wb') as temp_file:
                    total_size = int(download_response.headers.get('content-length', 0))
                    downloaded = 0
                    
                    logger.info(f"Total size: {total_size} bytes")
                    
                    for chunk in download_response.iter_content(chunk_size=8192):
                        if chunk:
                            temp_file.write(chunk)
                            downloaded += len(chunk)
                            
                            if progress_callback and total_size > 0:
                                progress = 10 + int((downloaded / total_size) * 60)
                                if downloaded % 100000 == 0:  # Log every 100KB
                                    logger.debug(f"Downloaded: {downloaded}/{total_size} bytes")
                                progress_callback(progress, f"Downloading... {downloaded}/{total_size} bytes")
                    
                    temp_zip_path = temp_file.name
                
                logger.info(f"✅ Download complete: {temp_zip_path}")
                
                if progress_callback:
                    progress_callback(70, "Extracting SQLMap...")
                
                # Extract SQLMap to writable directory
                sqlmap_dir = os.path.join(self.work_dir, "sqlmap")
                if os.path.exists(sqlmap_dir):
                    import shutil
                    logger.info(f"Removing existing sqlmap directory: {sqlmap_dir}")
                    shutil.rmtree(sqlmap_dir)
                
                logger.info(f"Extracting ZIP file to: {self.work_dir}")
                
                # Change to writable directory for extraction
                original_dir = os.getcwd()
                try:
                    os.chdir(self.work_dir)
                    logger.info(f"Changed to directory: {os.getcwd()}")
                    
                    with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
                        # Extract all files
                        zip_ref.extractall()
                        
                        # Find the extracted folder (usually sqlmap-master)
                        logger.info("Looking for sqlmap directory...")
                        for item in os.listdir('.'):
                            if item.startswith('sqlmap-') and os.path.isdir(item):
                                logger.info(f"Found: {item}, renaming to sqlmap")
                                os.rename(item, 'sqlmap')
                                break
                        
                        if not os.path.exists('sqlmap'):
                            raise Exception("SQLMap directory not found after extraction")
                    
                    logger.info(f"✅ Extraction complete")
                    
                    # Verify sqlmap.py exists
                    sqlmap_py = os.path.join('sqlmap', 'sqlmap.py')
                    if not os.path.exists(sqlmap_py):
                        raise Exception(f"sqlmap.py not found at: {sqlmap_py}")
                    
                    logger.info(f"✅ sqlmap.py found at: {os.path.abspath(sqlmap_py)}")
                    
                finally:
                    # Change back to original directory
                    os.chdir(original_dir)
                    logger.info(f"Changed back to: {os.getcwd()}")
                
            finally:
                # Clean up temp file
                if temp_zip_path and os.path.exists(temp_zip_path):
                    os.unlink(temp_zip_path)
                    logger.info("Temporary zip file deleted")
            
            if progress_callback:
                progress_callback(95, "Updating version info...")
            
            # Update version file
            version = 'master'
            self.update_version_file(version)
            
            if progress_callback:
                progress_callback(100, "Installation complete!")
            
            logger.info("🎉 SQLMap installation complete!")
            
            return {
                'status': 'success',
                'version': version,
                'path': os.path.abspath(os.path.join(sqlmap_dir, 'sqlmap.py'))
            }
            
        except Exception as e:
            logger.error(f"❌ Error downloading SQLMap: {e}", exc_info=True)
            return {
                'status': 'error',
                'message': f"Download failed: {str(e)}"
            }
    
    def update_version_file(self, version):
        """Update the local version file"""
        try:
            version_data = {
                'version': version,
                'installed_at': datetime.now().isoformat(),
                'source': 'github'
            }
            
            with open(self.version_file, 'w') as f:
                json.dump(version_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error updating version file: {e}")
    
    def is_sqlmap_installed(self):
        """Check if SQLMap is installed"""
        sqlmap_dir = os.path.join(self.work_dir, 'sqlmap')
        sqlmap_py = os.path.join(sqlmap_dir, 'sqlmap.py')
        return os.path.exists(sqlmap_dir) and os.path.exists(sqlmap_py)
    
    def get_sqlmap_path(self):
        """Get SQLMap installation path"""
        if self.is_sqlmap_installed():
            return os.path.abspath(os.path.join(self.work_dir, 'sqlmap', 'sqlmap.py'))
        return None
    
    def install_requirements(self):
        """Install SQLMap Python requirements"""
        try:
            requirements_file = "sqlmap/requirements.txt"
            if os.path.exists(requirements_file):
                import subprocess
                subprocess.run([
                    'pip', 'install', '-r', requirements_file
                ], capture_output=True, text=True)
        except Exception as e:
            logger.warning(f"Could not install requirements: {e}")