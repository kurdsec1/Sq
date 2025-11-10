"""
SQLMap Wrapper for Android
Handles SQLMap execution in Android environment
"""
import os
import sys
import logging
import subprocess
from github_manager import GitHubManager

logger = logging.getLogger(__name__)

class SQLMapWrapper:
    """Wrapper for SQLMap execution"""
    
    def __init__(self):
        self.github_manager = GitHubManager()
        self.sqlmap_path = None
        self.is_ready = False
        self._initialize()
    
    def _initialize(self):
        """Initialize SQLMap"""
        try:
            # Check if SQLMap is installed
            if self.github_manager.is_sqlmap_installed():
                self.sqlmap_path = self.github_manager.get_sqlmap_path()
                self.is_ready = True
                logger.info(f"✅ SQLMap ready at: {self.sqlmap_path}")
            else:
                logger.warning("⚠️ SQLMap not installed. Will download on first use.")
        except Exception as e:
            logger.error(f"❌ SQLMap initialization error: {e}")
    
    def ensure_installed(self):
        """Ensure SQLMap is installed"""
        if self.is_ready and self.sqlmap_path and os.path.exists(self.sqlmap_path):
            return True
        
        try:
            logger.info("📥 Downloading SQLMap from GitHub...")
            result = self.github_manager.download_sqlmap()
            
            if result['status'] == 'success':
                self.sqlmap_path = self.github_manager.get_sqlmap_path()
                self.is_ready = True
                logger.info(f"✅ SQLMap installed at: {self.sqlmap_path}")
                return True
            else:
                logger.error(f"❌ Download failed: {result.get('message')}")
                return False
        except Exception as e:
            logger.error(f"❌ Installation error: {e}")
            return False
    
    def get_command(self, args):
        """Get SQLMap command with arguments"""
        if not self.ensure_installed():
            raise Exception("SQLMap kurulu değil ve indirilemedi")
        
        # Check if we're on Android
        is_android = 'chaquopy' in sys.executable or 'android' in sys.platform.lower()
        
        if is_android:
            # Android: Use Python interpreter with sqlmap.py
            if not self.sqlmap_path or not os.path.exists(self.sqlmap_path):
                raise Exception(f"SQLMap scripti bulunamadı: {self.sqlmap_path}")
            
            # Build command: python sqlmap.py [args]
            command = [sys.executable, self.sqlmap_path] + args
            logger.debug(f"🤖 Android command: {' '.join(command)}")
            return command
        else:
            # Normal environment: Use sqlmap directly
            command = ['sqlmap'] + args
            logger.debug(f"💻 Normal command: {' '.join(command)}")
            return command
    
    def execute(self, args, timeout=60):
        """Execute SQLMap with given arguments"""
        try:
            command = self.get_command(args)
            
            logger.info(f"🚀 Executing SQLMap...")
            process = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                'success': process.returncode == 0,
                'returncode': process.returncode,
                'stdout': process.stdout,
                'stderr': process.stderr
            }
        except subprocess.TimeoutExpired:
            logger.error(f"⏱️ SQLMap timeout after {timeout}s")
            return {
                'success': False,
                'error': f'Timeout after {timeout} seconds'
            }
        except Exception as e:
            logger.error(f"❌ Execution error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_status(self):
        """Get SQLMap status"""
        return {
            'installed': self.is_ready,
            'path': self.sqlmap_path,
            'version': self.github_manager.get_current_version() if self.is_ready else 'not_installed'
        }
