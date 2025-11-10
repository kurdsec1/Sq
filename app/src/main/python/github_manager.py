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
        self.version_file = "sqlmap_version.json"
        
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
            # Get latest release download URL
            url = f"{self.github_api_base}/repos/{self.sqlmap_repo}/releases/latest"
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                return {
                    'status': 'error',
                    'message': f"Failed to get release info: {response.status_code}"
                }
            
            release_info = response.json()
            download_url = f"{self.download_base}/{self.sqlmap_repo}/archive/refs/heads/master.zip"
            
            if progress_callback:
                progress_callback(10, "Downloading SQLMap...")
            
            # Download the ZIP file
            download_response = requests.get(download_url, stream=True, timeout=30)
            
            if download_response.status_code != 200:
                return {
                    'status': 'error',
                    'message': f"Download failed: {download_response.status_code}"
                }
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip') as temp_file:
                total_size = int(download_response.headers.get('content-length', 0))
                downloaded = 0
                
                for chunk in download_response.iter_content(chunk_size=8192):
                    if chunk:
                        temp_file.write(chunk)
                        downloaded += len(chunk)
                        
                        if progress_callback and total_size > 0:
                            progress = 10 + int((downloaded / total_size) * 60)
                            progress_callback(progress, f"Downloading... {downloaded}/{total_size} bytes")
                
                temp_zip_path = temp_file.name
            
            if progress_callback:
                progress_callback(70, "Extracting SQLMap...")
            
            # Extract SQLMap
            sqlmap_dir = "sqlmap"
            if os.path.exists(sqlmap_dir):
                import shutil
                shutil.rmtree(sqlmap_dir)
            
            with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
                # Extract all files
                zip_ref.extractall()
                
                # Find the extracted folder (usually sqlmap-master)
                for item in os.listdir('.'):
                    if item.startswith('sqlmap-') and os.path.isdir(item):
                        # Rename to sqlmap
                        os.rename(item, sqlmap_dir)
                        break
            
            # Clean up temp file
            os.unlink(temp_zip_path)
            
            if progress_callback:
                progress_callback(90, "Installing requirements...")
            
            # Install requirements if possible
            self.install_requirements()
            
            if progress_callback:
                progress_callback(95, "Updating version info...")
            
            # Update version file
            version = release_info.get('tag_name', 'latest')
            self.update_version_file(version)
            
            if progress_callback:
                progress_callback(100, "Installation complete!")
            
            return {
                'status': 'success',
                'version': version,
                'path': os.path.abspath(sqlmap_dir)
            }
            
        except Exception as e:
            logger.error(f"Error downloading SQLMap: {e}")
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
        return os.path.exists('sqlmap') and os.path.exists('sqlmap/sqlmap.py')
    
    def get_sqlmap_path(self):
        """Get SQLMap installation path"""
        if self.is_sqlmap_installed():
            return os.path.abspath('sqlmap/sqlmap.py')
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