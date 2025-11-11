"""
SQLMap Test Methods
Tests different ways to execute SQLMap and shows which one works
"""
import os
import sys
import subprocess
import logging
import time
import tempfile
from datetime import datetime

logger = logging.getLogger(__name__)

class SQLMapTester:
    """Test different methods of running SQLMap"""
    
    def __init__(self, sqlmap_path):
        self.sqlmap_path = sqlmap_path
        self.sqlmap_dir = os.path.dirname(sqlmap_path) if sqlmap_path else None
        self.test_results = {}
        self.test_logs = {}
        
    def test_all_methods(self, test_url="http://testphp.vulnweb.com/artists.php?artist=1"):
        """Test all available methods to run SQLMap"""
        logger.info("🧪 Starting SQLMap method tests...")
        
        methods = [
            ("method_1", "subprocess.Popen (list command)", self._test_popen_list),
            ("method_2", "subprocess.Popen (shell=True)", self._test_popen_shell),
            ("method_3", "subprocess.run (list command)", self._test_run_list),
            ("method_4", "subprocess.run (shell=True)", self._test_run_shell),
            ("method_5", "os.system", self._test_os_system),
            ("method_6", "Python direct execution", self._test_python_direct),
            ("method_7", "Android Chaquopy specific", self._test_android_chaquopy),
            ("method_8", "Communicate method", self._test_communicate),
            ("method_9", "Simple SQL test (no SQLMap)", self._test_simple_sql),
            ("method_10", "Android Native Python API", self._test_android_native),
            ("method_11", "Java ProcessBuilder", self._test_java_processbuilder),
            ("method_12", "Java Runtime.exec", self._test_java_runtime_exec),
            ("method_13", "Direct Import (importlib)", self._test_direct_import),
            ("method_14", "Portable Launcher (exec)", self._test_portable_launcher),
            ("method_15", "API Server Mode (NO ARGPARSE!)", self._test_api_server),
        ]
        
        results = {}
        
        for method_id, method_name, test_func in methods:
            logger.info(f"\n{'='*60}")
            logger.info(f"Testing: {method_name}")
            logger.info(f"{'='*60}")
            
            try:
                result = test_func(test_url)
                results[method_id] = {
                    'name': method_name,
                    'status': result['status'],
                    'output': result.get('output', ''),
                    'error': result.get('error', ''),
                    'execution_time': result.get('execution_time', 0),
                    'command': result.get('command', ''),
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                if result['status'] == 'success':
                    logger.info(f"✅ {method_name} - BAŞARILI!")
                else:
                    logger.error(f"❌ {method_name} - BAŞARISIZ: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                logger.error(f"❌ {method_name} - EXCEPTION: {str(e)}")
                results[method_id] = {
                    'name': method_name,
                    'status': 'error',
                    'output': '',
                    'error': str(e),
                    'execution_time': 0,
                    'command': '',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
        
        self.test_results = results
        return results
    
    def _test_popen_list(self, test_url):
        """Test Method 1: subprocess.Popen with list command"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        # Build command as list
        command = [sys.executable, self.sqlmap_path, '-u', test_url, '--batch', '--dbs', '--threads=1']
        command_str = ' '.join(command)
        
        try:
            logger.info(f"Command: {command_str}")
            
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
            
            output_lines = []
            error_lines = []
            
            # Read output with timeout
            timeout = 30
            start = time.time()
            
            while True:
                if time.time() - start > timeout:
                    process.kill()
                    return {
                        'status': 'timeout',
                        'error': f'Timeout after {timeout} seconds',
                        'output': '\n'.join(output_lines),
                        'command': command_str,
                        'execution_time': time.time() - start_time
                    }
                
                line = process.stdout.readline()
                if not line:
                    break
                
                output_lines.append(line.strip())
                logger.debug(f"OUTPUT: {line.strip()}")
                
                # Check for success indicators
                if 'available databases' in line.lower() or 'back-end DBMS' in line:
                    process.kill()
                    return {
                        'status': 'success',
                        'output': '\n'.join(output_lines),
                        'command': command_str,
                        'execution_time': time.time() - start_time
                    }
            
            process.wait()
            
            # Read any remaining stderr
            stderr = process.stderr.read()
            if stderr:
                error_lines.append(stderr)
            
            execution_time = time.time() - start_time
            
            if process.returncode == 0 or len(output_lines) > 10:
                return {
                    'status': 'success',
                    'output': '\n'.join(output_lines),
                    'command': command_str,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {process.returncode}',
                    'output': '\n'.join(output_lines + error_lines),
                    'command': command_str,
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'command': command_str,
                'execution_time': time.time() - start_time
            }
    
    def _test_popen_shell(self, test_url):
        """Test Method 2: subprocess.Popen with shell=True"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        # Build command as string
        command = f'{sys.executable} "{self.sqlmap_path}" -u {test_url} --batch --dbs --threads=1'
        
        try:
            logger.info(f"Command: {command}")
            
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
            
            output_lines = []
            timeout = 30
            start = time.time()
            
            while True:
                if time.time() - start > timeout:
                    process.kill()
                    return {
                        'status': 'timeout',
                        'error': f'Timeout after {timeout} seconds',
                        'output': '\n'.join(output_lines),
                        'command': command,
                        'execution_time': time.time() - start_time
                    }
                
                line = process.stdout.readline()
                if not line:
                    break
                
                output_lines.append(line.strip())
                
                if 'available databases' in line.lower() or 'back-end DBMS' in line:
                    process.kill()
                    return {
                        'status': 'success',
                        'output': '\n'.join(output_lines),
                        'command': command,
                        'execution_time': time.time() - start_time
                    }
            
            process.wait()
            execution_time = time.time() - start_time
            
            if process.returncode == 0 or len(output_lines) > 10:
                return {
                    'status': 'success',
                    'output': '\n'.join(output_lines),
                    'command': command,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {process.returncode}',
                    'output': '\n'.join(output_lines),
                    'command': command,
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'command': command,
                'execution_time': time.time() - start_time
            }
    
    def _test_run_list(self, test_url):
        """Test Method 3: subprocess.run with list command"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        command = [sys.executable, self.sqlmap_path, '-u', test_url, '--batch', '--dbs', '--threads=1']
        command_str = ' '.join(command)
        
        try:
            logger.info(f"Command: {command_str}")
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            execution_time = time.time() - start_time
            
            output = result.stdout + result.stderr
            
            if result.returncode == 0 or 'available databases' in output.lower() or len(output) > 100:
                return {
                    'status': 'success',
                    'output': output,
                    'command': command_str,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {result.returncode}',
                    'output': output,
                    'command': command_str,
                    'execution_time': execution_time
                }
                
        except subprocess.TimeoutExpired:
            return {
                'status': 'timeout',
                'error': 'Timeout after 30 seconds',
                'command': command_str,
                'execution_time': time.time() - start_time
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'command': command_str,
                'execution_time': time.time() - start_time
            }
    
    def _test_run_shell(self, test_url):
        """Test Method 4: subprocess.run with shell=True"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        command = f'{sys.executable} "{self.sqlmap_path}" -u {test_url} --batch --dbs --threads=1'
        
        try:
            logger.info(f"Command: {command}")
            
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            execution_time = time.time() - start_time
            output = result.stdout + result.stderr
            
            if result.returncode == 0 or 'available databases' in output.lower() or len(output) > 100:
                return {
                    'status': 'success',
                    'output': output,
                    'command': command,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {result.returncode}',
                    'output': output,
                    'command': command,
                    'execution_time': execution_time
                }
                
        except subprocess.TimeoutExpired:
            return {
                'status': 'timeout',
                'error': 'Timeout after 30 seconds',
                'command': command,
                'execution_time': time.time() - start_time
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'command': command,
                'execution_time': time.time() - start_time
            }
    
    def _test_os_system(self, test_url):
        """Test Method 5: os.system"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        # Create temp file for output
        temp_output = tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.txt')
        temp_output_path = temp_output.name
        temp_output.close()
        
        command = f'{sys.executable} "{self.sqlmap_path}" -u {test_url} --batch --dbs --threads=1 > {temp_output_path} 2>&1'
        
        try:
            logger.info(f"Command: {command}")
            
            return_code = os.system(command)
            
            execution_time = time.time() - start_time
            
            # Read output
            with open(temp_output_path, 'r') as f:
                output = f.read()
            
            # Clean up
            os.unlink(temp_output_path)
            
            if return_code == 0 or 'available databases' in output.lower() or len(output) > 100:
                return {
                    'status': 'success',
                    'output': output,
                    'command': command,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {return_code}',
                    'output': output,
                    'command': command,
                    'execution_time': execution_time
                }
                
        except Exception as e:
            # Clean up on error
            if os.path.exists(temp_output_path):
                os.unlink(temp_output_path)
            
            return {
                'status': 'error',
                'error': str(e),
                'command': command,
                'execution_time': time.time() - start_time
            }
    
    def _test_python_direct(self, test_url):
        """Test Method 6: Direct Python execution"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        # Create a wrapper script
        wrapper_script = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py')
        wrapper_script.write(f"""
import sys
sys.path.insert(0, '{os.path.dirname(self.sqlmap_path)}')

# Mock sys.argv for sqlmap
sys.argv = ['sqlmap.py', '-u', '{test_url}', '--batch', '--dbs', '--threads=1']

try:
    import sqlmap
    print("SQLMap imported successfully")
except ImportError as e:
    print(f"Failed to import sqlmap: {{e}}")
    sys.exit(1)
""")
        wrapper_script.close()
        wrapper_path = wrapper_script.name
        
        command = [sys.executable, wrapper_path]
        command_str = ' '.join(command)
        
        try:
            logger.info(f"Command: {command_str}")
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            execution_time = time.time() - start_time
            
            # Clean up
            os.unlink(wrapper_path)
            
            output = result.stdout + result.stderr
            
            if 'imported successfully' in output or 'available databases' in output.lower():
                return {
                    'status': 'success',
                    'output': output,
                    'command': command_str,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {result.returncode}',
                    'output': output,
                    'command': command_str,
                    'execution_time': execution_time
                }
                
        except subprocess.TimeoutExpired:
            os.unlink(wrapper_path)
            return {
                'status': 'timeout',
                'error': 'Timeout after 30 seconds',
                'command': command_str,
                'execution_time': time.time() - start_time
            }
        except Exception as e:
            if os.path.exists(wrapper_path):
                os.unlink(wrapper_path)
            
            return {
                'status': 'error',
                'error': str(e),
                'command': command_str,
                'execution_time': time.time() - start_time
            }
    
    def get_working_methods(self):
        """Get list of working methods"""
        working = []
        for method_id, result in self.test_results.items():
            if result['status'] == 'success':
                working.append({
                    'id': method_id,
                    'name': result['name'],
                    'execution_time': result['execution_time']
                })
        return working
    
    def get_best_method(self):
        """Get the best working method (fastest)"""
        working = self.get_working_methods()
        if not working:
            return None
        
        # Sort by execution time
        working.sort(key=lambda x: x['execution_time'])
        return working[0]
    
    def _test_android_chaquopy(self, test_url):
        """Test Method 7: Android Chaquopy specific method"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        try:
            # Check if we're on Android
            is_android = 'chaquopy' in sys.executable.lower() or 'android' in sys.platform.lower()
            
            if not is_android:
                return {
                    'status': 'skipped',
                    'error': 'Not running on Android/Chaquopy',
                    'execution_time': time.time() - start_time
                }
            
            # Android specific approach with Chaquopy
            try:
                from com.chaquo.python import Python
                python_platform = Python.getPlatform()
                files_dir = python_platform.getApplication().getFilesDir().getPath()
                
                # Use files directory path
                sqlmap_in_files = os.path.join(files_dir, "sqlmap", "sqlmap.py")
                
                if os.path.exists(sqlmap_in_files):
                    sqlmap_script = sqlmap_in_files
                else:
                    sqlmap_script = self.sqlmap_path
                
                logger.info(f"Using SQLMap at: {sqlmap_script}")
                
            except ImportError:
                sqlmap_script = self.sqlmap_path
            
            command = [sys.executable, sqlmap_script, '-u', test_url, '--batch', '--dbs', '--threads=1']
            command_str = ' '.join(command)
            
            logger.info(f"Command: {command_str}")
            
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
            
            output_lines = []
            timeout = 30
            start = time.time()
            
            while True:
                if time.time() - start > timeout:
                    process.kill()
                    return {
                        'status': 'timeout',
                        'error': f'Timeout after {timeout} seconds',
                        'output': '\n'.join(output_lines),
                        'command': command_str,
                        'execution_time': time.time() - start_time
                    }
                
                line = process.stdout.readline()
                if not line:
                    break
                
                output_lines.append(line.strip())
                
                if 'available databases' in line.lower() or 'back-end DBMS' in line:
                    process.kill()
                    return {
                        'status': 'success',
                        'output': '\n'.join(output_lines),
                        'command': command_str,
                        'execution_time': time.time() - start_time
                    }
            
            process.wait()
            execution_time = time.time() - start_time
            
            if process.returncode == 0 or len(output_lines) > 10:
                return {
                    'status': 'success',
                    'output': '\n'.join(output_lines),
                    'command': command_str,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {process.returncode}',
                    'output': '\n'.join(output_lines),
                    'command': command_str,
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'command': command_str if 'command_str' in locals() else 'N/A',
                'execution_time': time.time() - start_time
            }
    
    def _test_communicate(self, test_url):
        """Test Method 8: Using communicate() instead of readline()"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        command = [sys.executable, self.sqlmap_path, '-u', test_url, '--batch', '--dbs', '--threads=1']
        command_str = ' '.join(command)
        
        try:
            logger.info(f"Command: {command_str}")
            
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # Use communicate with timeout
            try:
                output, error = process.communicate(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                output, error = process.communicate()
                return {
                    'status': 'timeout',
                    'error': 'Timeout after 30 seconds',
                    'output': output[:500],
                    'command': command_str,
                    'execution_time': time.time() - start_time
                }
            
            execution_time = time.time() - start_time
            
            combined_output = output + error
            
            if process.returncode == 0 or 'available databases' in combined_output.lower() or len(output) > 100:
                return {
                    'status': 'success',
                    'output': combined_output,
                    'command': command_str,
                    'execution_time': execution_time
                }
            else:
                return {
                    'status': 'failed',
                    'error': f'Exit code: {process.returncode}',
                    'output': combined_output,
                    'command': command_str,
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'command': command_str,
                'execution_time': time.time() - start_time
            }
    
    def _test_android_native(self, test_url):
        """Test Method 10: Android Native Python API (No subprocess)"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        try:
            logger.info("Testing Android Native Python API method...")
            
            # Import the Android runner
            from sqlmap_android_runner import SQLMapAndroidRunner
            
            # Create runner
            runner = SQLMapAndroidRunner(self.sqlmap_path)
            
            # Run SQLMap
            logger.info(f"Running SQLMap natively with: {test_url}")
            result = runner.run_sqlmap(['-u', test_url, '--batch', '--dbs', '--threads=1'])
            
            execution_time = time.time() - start_time
            
            if result['status'] == 'completed':
                output = '\n'.join(result['output'][:100])  # First 100 lines
                
                return {
                    'status': 'success',
                    'output': output,
                    'command': f'Python API: sqlmap.main() with args',
                    'execution_time': execution_time,
                    'note': 'Native Python API - no subprocess'
                }
            else:
                return {
                    'status': 'failed',
                    'error': result.get('error', 'Unknown error'),
                    'output': '\n'.join(result['output'][:50]),
                    'command': 'Python API: sqlmap.main()',
                    'execution_time': execution_time
                }
                
        except ImportError as e:
            return {
                'status': 'error',
                'error': f'sqlmap_android_runner not available: {str(e)}',
                'execution_time': time.time() - start_time
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': time.time() - start_time
            }
    
    def _test_java_processbuilder(self, test_url):
        """Test Method 11: Java ProcessBuilder (Termux-like)"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        try:
            logger.info("Testing Java ProcessBuilder method...")
            
            from sqlmap_java_bridge import SQLMapJavaBridge
            
            bridge = SQLMapJavaBridge(self.sqlmap_path)
            result = bridge.run_with_java_process(['-u', test_url, '--batch', '--dbs', '--threads=1'])
            
            execution_time = time.time() - start_time
            
            output = '\n'.join(result.get('output', [])[:100])
            
            if result['status'] == 'completed':
                return {
                    'status': 'success',
                    'output': output,
                    'command': 'Java ProcessBuilder',
                    'execution_time': execution_time,
                    'note': 'Termux-like execution'
                }
            else:
                return {
                    'status': 'failed',
                    'error': result.get('error', 'Unknown error'),
                    'output': output,
                    'command': 'Java ProcessBuilder',
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': time.time() - start_time
            }
    
    def _test_java_runtime_exec(self, test_url):
        """Test Method 12: Java Runtime.exec()"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        try:
            logger.info("Testing Java Runtime.exec method...")
            
            from sqlmap_java_bridge import SQLMapJavaBridge
            
            bridge = SQLMapJavaBridge(self.sqlmap_path)
            result = bridge.run_with_runtime_exec(['-u', test_url, '--batch', '--dbs', '--threads=1'])
            
            execution_time = time.time() - start_time
            
            output = '\n'.join(result.get('output', [])[:100])
            
            if result['status'] == 'completed':
                return {
                    'status': 'success',
                    'output': output,
                    'command': 'Java Runtime.exec',
                    'execution_time': execution_time,
                    'note': 'Alternative Java execution'
                }
            else:
                return {
                    'status': 'failed',
                    'error': result.get('error', 'Unknown error'),
                    'output': output,
                    'command': 'Java Runtime.exec',
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': time.time() - start_time
            }
    
    def _test_direct_import(self, test_url):
        """Test Method 13: Direct Import using importlib (NO subprocess)"""
        start_time = time.time()
        
        try:
            logger.info("Testing Direct Import method...")
            
            from sqlmap_direct import get_sqlmap_direct
            
            sqlmap_direct = get_sqlmap_direct()
            
            if not sqlmap_direct.is_available():
                return {
                    'status': 'error',
                    'error': 'SQLMap not available. Build APK with SQLMap in assets.',
                    'execution_time': time.time() - start_time
                }
            
            result = sqlmap_direct.run(['-u', test_url, '--batch', '--dbs', '--threads=1'])
            
            execution_time = time.time() - start_time
            
            output = '\n'.join(result.get('output', [])[:100])
            
            if result['status'] == 'completed':
                return {
                    'status': 'success',
                    'output': output,
                    'command': 'importlib.util.spec_from_file_location',
                    'execution_time': execution_time,
                    'note': 'Direct import - NO subprocess - Best for Android!'
                }
            else:
                return {
                    'status': 'failed',
                    'error': result.get('error', 'Unknown error'),
                    'output': output,
                    'command': 'Direct import',
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': time.time() - start_time
            }
    
    def _test_portable_launcher(self, test_url):
        """Test Method 14: Portable Launcher using exec()"""
        start_time = time.time()
        
        if not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': f'SQLMap not found at: {self.sqlmap_path}',
                'execution_time': 0
            }
        
        try:
            logger.info("Testing Portable Launcher (exec) method...")
            
            # Get SQLMap directory
            sqlmap_dir = os.path.dirname(self.sqlmap_path)
            
            # Save original state
            original_argv = sys.argv.copy()
            original_cwd = os.getcwd()
            
            # Change to SQLMap directory
            os.chdir(sqlmap_dir)
            
            # Set argv
            sys.argv = ['sqlmap.py', '-u', test_url, '--batch', '--dbs', '--threads=1']
            
            # Read and exec SQLMap
            with open(self.sqlmap_path, 'r', encoding='utf-8') as f:
                code = f.read()
            
            # Capture output
            import io
            from contextlib import redirect_stdout, redirect_stderr
            
            output_buffer = io.StringIO()
            error_buffer = io.StringIO()
            
            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                exec(code, {
                    '__name__': '__main__',
                    '__file__': self.sqlmap_path
                })
            
            # Restore
            sys.argv = original_argv
            os.chdir(original_cwd)
            
            execution_time = time.time() - start_time
            
            output = output_buffer.getvalue()
            
            return {
                'status': 'success',
                'output': output[:500],
                'command': 'exec(sqlmap_code)',
                'execution_time': execution_time,
                'note': 'Portable launcher - exec() method'
            }
            
        except Exception as e:
            # Restore on error
            sys.argv = original_argv if 'original_argv' in locals() else sys.argv
            os.chdir(original_cwd if 'original_cwd' in locals() else '/')
            
            return {
                'status': 'failed',
                'error': str(e),
                'execution_time': time.time() - start_time
            }
    
    def _test_simple_sql(self, test_url):
        """Test Method 9: Simple SQL injection test without SQLMap"""
        start_time = time.time()
        
        try:
            import requests
            
            test_payloads = [
                "' OR '1'='1",
                "' UNION SELECT 1--",
                "' AND 1=1--",
            ]
            
            results = []
            vulnerable = False
            
            for payload in test_payloads:
                try:
                    # Add payload to URL
                    if '?' in test_url:
                        test_url_with_payload = f"{test_url}{payload}"
                    else:
                        test_url_with_payload = f"{test_url}?id=1{payload}"
                    
                    response = requests.get(test_url_with_payload, timeout=5)
                    
                    # Check for SQL errors or unusual behavior
                    if any(keyword in response.text.lower() for keyword in ['sql', 'mysql', 'error', 'syntax']):
                        vulnerable = True

    def _test_api_server(self, test_url):
        """Test Method 15: SQLMap API Server Mode (NO ARGPARSE CONFLICTS!)"""
        start_time = time.time()
        
        try:
            logger.info("Testing API Server method...")
            
            from sqlmap_api_runner import get_sqlmap_api
            
            sqlmap_api = get_sqlmap_api(self.sqlmap_path)
            
            if not sqlmap_api.sqlmap_path or not os.path.exists(sqlmap_api.sqlmap_path):
                return {
                    'status': 'error',
                    'error': 'SQLMap not available',
                    'execution_time': time.time() - start_time
                }
            
            result = sqlmap_api.run(['-u', test_url, '--batch', '--dbs', '--threads=1'])
            
            execution_time = time.time() - start_time
            
            output = '\n'.join(result.get('output', [])[:100])
            
            if result['status'] == 'completed':
                return {
                    'status': 'success',
                    'output': output,
                    'command': 'SQLMap API Server',
                    'execution_time': execution_time,
                    'note': 'API mode - NO argparse conflicts - Best solution!'
                }
            else:
                return {
                    'status': 'failed',
                    'error': result.get('error', 'Unknown error'),
                    'output': output,
                    'command': 'API Server',
                    'execution_time': execution_time
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': time.time() - start_time
            }

                    
                    results.append({
                        "payload": payload,
                        "status_code": response.status_code,
                        "vulnerable": vulnerable
                    })
                    
                except Exception as e:
                    results.append({
                        "payload": payload,
                        "error": str(e)
                    })
            
            execution_time = time.time() - start_time
            
            output = f"Simple SQL Injection Test Results:\n"
            output += f"Tested {len(test_payloads)} payloads\n"
            output += f"Potentially vulnerable: {vulnerable}\n\n"
            for result in results:
                output += f"Payload: {result.get('payload')}\n"
                if 'error' in result:
                    output += f"  Error: {result['error']}\n"
                else:
                    output += f"  Status: {result.get('status_code')}\n"
                    output += f"  Vulnerable: {result.get('vulnerable')}\n"
            
            return {
                'status': 'success' if vulnerable else 'completed',
                'output': output,
                'command': 'Simple HTTP requests with SQL payloads',
                'execution_time': execution_time,
                'note': 'This is a basic test, not as comprehensive as SQLMap'
            }
            
        except ImportError:
            return {
                'status': 'error',
                'error': 'requests library not available',
                'execution_time': time.time() - start_time
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'execution_time': time.time() - start_time
            }
