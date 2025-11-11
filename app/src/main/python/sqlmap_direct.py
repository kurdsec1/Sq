"""
SQLMap Direct Runner - NO SUBPROCESS
Uses importlib to run SQLMap as a Python module
"""
import os
import sys
import logging
import importlib.util
import io
from contextlib import redirect_stdout, redirect_stderr

logger = logging.getLogger(__name__)

class SQLMapDirect:
    """Run SQLMap directly as Python module"""
    
    def __init__(self):
        self.sqlmap_path = None
        self.sqlmap_dir = None
        self._setup_sqlmap()
    
    def _setup_sqlmap(self):
        """Setup SQLMap from assets or internal storage"""
        try:
            # Try to get Android context
            from com.chaquo.python import Python
            context = Python.getPlatform().getApplication()
            files_dir = context.getFilesDir().getPath()
            
            # Check internal storage first
            internal_sqlmap = os.path.join(files_dir, 'sqlmap', 'sqlmap.py')
            
            if os.path.exists(internal_sqlmap):
                self.sqlmap_path = internal_sqlmap
                self.sqlmap_dir = os.path.dirname(internal_sqlmap)
                logger.info(f"✅ SQLMap found: {self.sqlmap_path}")
                return True
            
            # Try to copy from assets
            logger.info("SQLMap not in internal storage, checking assets...")
            if self._copy_from_assets(context, files_dir):
                self.sqlmap_path = internal_sqlmap
                self.sqlmap_dir = os.path.dirname(internal_sqlmap)
                logger.info(f"✅ SQLMap copied from assets: {self.sqlmap_path}")
                return True
            
            logger.error("❌ SQLMap not found in assets or internal storage")
            return False
            
        except ImportError:
            # Not on Android - try current directory
            if os.path.exists('sqlmap/sqlmap.py'):
                self.sqlmap_path = os.path.abspath('sqlmap/sqlmap.py')
                self.sqlmap_dir = os.path.dirname(self.sqlmap_path)
                logger.info(f"✅ SQLMap found: {self.sqlmap_path}")
                return True
            
            logger.error("❌ SQLMap not found")
            return False
    
    def _copy_from_assets(self, context, files_dir):
        """Copy SQLMap from assets to internal storage"""
        try:
            assets = context.getAssets()
            
            # Check if sqlmap exists in assets
            assets_list = list(assets.list(""))
            if "sqlmap" not in assets_list:
                logger.error("SQLMap not found in assets")
                return False
            
            logger.info("Copying SQLMap from assets...")
            
            target_dir = os.path.join(files_dir, "sqlmap")
            os.makedirs(target_dir, exist_ok=True)
            
            # Track copied files
            copied_files = 0
            total_bytes = 0
            
            # Recursive copy helper
            def copy_recursive(asset_path, target_path):
                nonlocal copied_files, total_bytes
                try:
                    # List items
                    items = assets.list(asset_path)
                    
                    if not items or len(items) == 0:
                        # This is a file
                        input_stream = assets.open(asset_path)
                        
                        # Create directories
                        os.makedirs(os.path.dirname(target_path), exist_ok=True)
                        
                        # Copy file in chunks (CRITICAL FIX)
                        with open(target_path, 'wb') as f:
                            chunk_size = 8192  # 8KB chunks
                            while True:
                                chunk = input_stream.read(chunk_size)
                                if not chunk or len(chunk) == 0:
                                    break
                                f.write(chunk)
                                total_bytes += len(chunk)
                        
                        input_stream.close()
                        copied_files += 1
                        
                        # Log progress every 100 files
                        if copied_files % 100 == 0:
                            logger.info(f"Copied {copied_files} files, {total_bytes / 1024 / 1024:.2f} MB")
                    else:
                        # This is a directory
                        os.makedirs(target_path, exist_ok=True)
                        for item in items:
                            copy_recursive(
                                f"{asset_path}/{item}",
                                os.path.join(target_path, item)
                            )
                except Exception as e:
                    logger.error(f"Error copying {asset_path}: {e}")
            
            # Start copying
            copy_recursive("sqlmap", target_dir)
            
            logger.info(f"✅ SQLMap copied successfully: {copied_files} files, {total_bytes / 1024 / 1024:.2f} MB")
            return True
            
        except Exception as e:
            logger.error(f"Failed to copy from assets: {e}", exc_info=True)
            return False
    
    def is_available(self):
        """Check if SQLMap is available"""
        return self.sqlmap_path is not None and os.path.exists(self.sqlmap_path)
    
    def run(self, args):
        """
        Run SQLMap with given arguments using direct import
        NO SUBPROCESS - pure Python
        
        Args:
            args: List like ['-u', 'http://...', '--batch', '--dbs']
        
        Returns:
            dict with status, output, databases
        """
        if not self.is_available():
            return {
                'status': 'error',
                'error': 'SQLMap not available',
                'output': []
            }
        
        logger.info(f"Running SQLMap with args: {args}")
        
        # Save original state
        original_argv = sys.argv.copy()
        original_path = sys.path.copy()
        original_cwd = os.getcwd()
        
        # Variables for finally block
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()
        
        try:
            # CRITICAL: Clean up any previous SQLMap imports and argparse state
            self._cleanup_previous_run()
            
            # Add SQLMap to path
            if self.sqlmap_dir not in sys.path:
                sys.path.insert(0, self.sqlmap_dir)
            
            # Change to SQLMap directory
            os.chdir(self.sqlmap_dir)
            
            # Set argv - IMPORTANT: Must be set BEFORE any imports
            sys.argv = ['sqlmap.py'] + args
            
            logger.info(f"Command: sqlmap.py {' '.join(args)}")
            
            # Import and run SQLMap
            logger.info(f"Loading SQLMap from: {self.sqlmap_path}")
            
            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                # Read and exec SQLMap code directly (avoids importlib issues)
                with open(self.sqlmap_path, 'r', encoding='utf-8') as f:
                    sqlmap_code = f.read()
                
                # Create execution environment
                exec_globals = {
                    '__name__': '__main__',
                    '__file__': self.sqlmap_path,
                    '__builtins__': __builtins__
                }
                
                # Execute SQLMap
                exec(sqlmap_code, exec_globals)
            
            # Get output
            output = output_buffer.getvalue()
            error = error_buffer.getvalue()
            
            output_lines = output.split('\n')
            
            # Parse databases
            databases = []
            for line in output_lines:
                if '[*]' in line and 'available databases' not in line.lower():
                    if line.strip().startswith('[*]'):
                        db = line.strip()[3:].strip()
                        if db and db not in databases:
                            databases.append(db)
            
            logger.info(f"✅ SQLMap completed. Found {len(databases)} databases")
            
            return {
                'status': 'completed',
                'output': output_lines,
                'databases': databases,
                'error': None
            }
            
        except SystemExit as e:
            # SQLMap calls sys.exit() - this is normal
            output = output_buffer.getvalue()
            output_lines = output.split('\n')
            
            # Parse databases even on SystemExit
            databases = []
            for line in output_lines:
                if '[*]' in line and 'available databases' not in line.lower():
                    if line.strip().startswith('[*]'):
                        db = line.strip()[3:].strip()
                        if db and db not in databases:
                            databases.append(db)
            
            logger.info(f"SQLMap exited with code: {e.code}")
            
            return {
                'status': 'completed',
                'output': output_lines,
                'databases': databases,
                'error': None
            }
            
        except Exception as e:
            logger.error(f"SQLMap execution error: {e}", exc_info=True)
            return {
                'status': 'failed',
                'error': str(e),
                'output': output_buffer.getvalue().split('\n')
            }
        
        finally:
            # Restore state
            sys.argv = original_argv
            sys.path = original_path
            os.chdir(original_cwd)
            
            # Clean up modules
            self._cleanup_previous_run()
    
    def _cleanup_previous_run(self):
        """Clean up any previous SQLMap imports and state"""
        # Remove all sqlmap-related modules
        to_remove = [k for k in list(sys.modules.keys()) if 'sqlmap' in k.lower() or k.startswith('lib.')]
        for mod in to_remove:
            try:
                del sys.modules[mod]
            except:
                pass
        
        # CRITICAL: Reset argparse to prevent conflicts
        try:
            import argparse
            # Force reload argparse module to reset state
            if 'argparse' in sys.modules:
                import importlib
                importlib.reload(argparse)
        except:
            pass

# Global instance
_sqlmap_direct = None

def get_sqlmap_direct():
    """Get global SQLMapDirect instance"""
    global _sqlmap_direct
    if _sqlmap_direct is None:
        _sqlmap_direct = SQLMapDirect()
    return _sqlmap_direct
