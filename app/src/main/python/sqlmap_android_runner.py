"""
SQLMap Android Runner
Runs SQLMap using Chaquopy Python instance instead of subprocess
"""
import os
import sys
import logging
import threading
import io
from contextlib import redirect_stdout, redirect_stderr

logger = logging.getLogger(__name__)

class SQLMapAndroidRunner:
    """Run SQLMap in Android using Python instance"""
    
    def __init__(self, sqlmap_path):
        self.sqlmap_path = sqlmap_path
        self.sqlmap_dir = os.path.dirname(sqlmap_path)
        
    def run_sqlmap(self, args, callback=None):
        """
        Run SQLMap with given arguments
        
        Args:
            args: List of arguments ['-u', 'url', '--batch', '--dbs']
            callback: Function to call with output lines
        
        Returns:
            dict with status, output, etc.
        """
        try:
            logger.info(f"Running SQLMap with args: {args}")
            
            # Save original sys.argv and path
            original_argv = sys.argv.copy()
            original_path = sys.path.copy()
            original_stdin = sys.stdin
            original_stdout = sys.stdout
            original_stderr = sys.stderr
            
            # Add SQLMap directory to path
            if self.sqlmap_dir not in sys.path:
                sys.path.insert(0, self.sqlmap_dir)
            
            # Set sys.argv for SQLMap
            sys.argv = ['sqlmap.py'] + args
            
            # Create mock I/O objects
            output_buffer = io.StringIO()
            error_buffer = io.StringIO()
            
            # Mock stdin (fileno issue fix)
            class MockStdin:
                def fileno(self):
                    return -1  # Return invalid fd
                def read(self, *args):
                    return ''
                def readline(self, *args):
                    return ''
                def isatty(self):
                    return False
                def close(self):
                    pass
            
            result = {
                'status': 'running',
                'output': [],
                'databases': [],
                'error': None
            }
            
            try:
                # Import and run SQLMap
                logger.info(f"Importing SQLMap from: {self.sqlmap_dir}")
                
                # Change to SQLMap directory
                original_cwd = os.getcwd()
                os.chdir(self.sqlmap_dir)
                
                # Replace stdin with mock
                sys.stdin = MockStdin()
                
                with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                    # Import sqlmap module
                    if 'sqlmap' in sys.modules:
                        del sys.modules['sqlmap']
                    
                    import sqlmap
                    
                    # Run SQLMap main
                    if hasattr(sqlmap, 'main'):
                        sqlmap.main()
                    else:
                        # Try to find and execute main function
                        import importlib
                        sqlmap_module = importlib.import_module('sqlmap')
                        if hasattr(sqlmap_module, 'main'):
                            sqlmap_module.main()
                        else:
                            raise Exception("SQLMap main function not found")
                
                # Get output
                output = output_buffer.getvalue()
                error = error_buffer.getvalue()
                
                result['output'] = output.split('\n')
                result['status'] = 'completed'
                
                # Parse databases
                for line in result['output']:
                    if '[*]' in line and 'available databases' not in line.lower():
                        # Extract database name
                        if line.strip().startswith('[*]'):
                            db_name = line.strip()[3:].strip()
                            if db_name and db_name not in result['databases']:
                                result['databases'].append(db_name)
                
                logger.info(f"✅ SQLMap completed. Found {len(result['databases'])} databases")
                
                # Restore working directory
                os.chdir(original_cwd)
                
            except Exception as e:
                logger.error(f"SQLMap execution error: {e}", exc_info=True)
                result['status'] = 'failed'
                result['error'] = str(e)
                result['output'] = output_buffer.getvalue().split('\n')
                
            finally:
                # Restore everything
                sys.argv = original_argv
                sys.path = original_path
                sys.stdin = original_stdin
                sys.stdout = original_stdout
                sys.stderr = original_stderr
                
                # Clean up SQLMap from modules
                modules_to_remove = [key for key in sys.modules.keys() if key.startswith('sqlmap')]
                for module in modules_to_remove:
                    del sys.modules[module]
            
            return result
            
        except Exception as e:
            logger.error(f"Runner error: {e}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'output': []
            }
    
    def run_sqlmap_async(self, args, callback=None):
        """Run SQLMap in background thread"""
        def thread_func():
            result = self.run_sqlmap(args, callback)
            if callback:
                callback(result)
        
        thread = threading.Thread(target=thread_func)
        thread.daemon = True
        thread.start()
        return thread
