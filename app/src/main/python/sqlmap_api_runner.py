"""
SQLMap API Runner - NO ARGPARSE CONFLICTS!
Uses SQLMap's built-in API server mode via threading
"""
import os
import sys
import time
import logging
import threading
import requests
from contextlib import redirect_stdout, redirect_stderr
import io

logger = logging.getLogger(__name__)

class SQLMapAPIRunner:
    """Run SQLMap via its API server mode - NO subprocess, NO argparse conflicts!"""
    
    def __init__(self, sqlmap_path):
        self.sqlmap_path = sqlmap_path
        self.sqlmap_dir = os.path.dirname(sqlmap_path) if sqlmap_path else None
        self.api_port = 8775
        self.api_url = f"http://127.0.0.1:{self.api_port}"
        self.server_thread = None
        self.server_running = False
    
    def start_api_server(self):
        """Start SQLMap API server in background thread"""
        if self.server_running:
            return True
        
        if not self.sqlmap_path or not os.path.exists(self.sqlmap_path):
            logger.error("SQLMap not found")
            return False
        
        def run_server():
            """Run API server in thread"""
            # Save original state
            original_argv = sys.argv.copy()
            original_path = sys.path.copy()
            original_cwd = os.getcwd()
            
            try:
                # Clean up previous imports
                to_remove = [k for k in list(sys.modules.keys()) if 'sqlmap' in k.lower() or k.startswith('lib.')]
                for mod in to_remove:
                    try:
                        del sys.modules[mod]
                    except:
                        pass
                
                # Add SQLMap to path
                if self.sqlmap_dir not in sys.path:
                    sys.path.insert(0, self.sqlmap_dir)
                
                # Change to SQLMap directory
                os.chdir(self.sqlmap_dir)
                
                # Set argv for API mode
                sys.argv = ['sqlmap.py', '--api', '-p', str(self.api_port)]
                
                logger.info(f"Starting SQLMap API server on port {self.api_port}...")
                
                # Suppress output
                output_buffer = io.StringIO()
                error_buffer = io.StringIO()
                
                with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                    # Execute SQLMap in API mode
                    with open(self.sqlmap_path, 'r', encoding='utf-8') as f:
                        sqlmap_code = f.read()
                    
                    exec_globals = {
                        '__name__': '__main__',
                        '__file__': self.sqlmap_path,
                        '__builtins__': __builtins__
                    }
                    
                    exec(sqlmap_code, exec_globals)
                
            except Exception as e:
                logger.error(f"API server error: {e}", exc_info=True)
            finally:
                # Restore state
                sys.argv = original_argv
                sys.path = original_path
                os.chdir(original_cwd)
                self.server_running = False
        
        # Start server in background thread
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        
        # Wait for server to start
        max_wait = 10
        for i in range(max_wait):
            time.sleep(1)
            try:
                response = requests.get(f"{self.api_url}/task/new", timeout=2)
                if response.status_code == 200:
                    self.server_running = True
                    logger.info("✅ SQLMap API server started successfully")
                    return True
            except:
                pass
        
        logger.error("❌ Failed to start SQLMap API server")
        return False
    
    def run(self, args):
        """
        Run SQLMap scan via API - NO argparse conflicts!
        
        Args:
            args: List like ['-u', 'http://...', '--batch', '--dbs']
        
        Returns:
            dict with status, output, databases
        """
        logger.info(f"Running SQLMap via API with args: {args}")
        
        # Parse args to API options
        options = self._parse_args_to_options(args)
        
        if not options.get('url'):
            return {
                'status': 'error',
                'error': 'No URL specified in arguments',
                'output': []
            }
        
        try:
            # Start API server if not running
            if not self.server_running:
                if not self.start_api_server():
                    return {
                        'status': 'error',
                        'error': 'Failed to start API server',
                        'output': []
                    }
            
            # Create new task
            response = requests.get(f"{self.api_url}/task/new")
            if response.status_code != 200:
                raise Exception(f"Failed to create task: {response.status_code}")
            
            task_id = response.json()['taskid']
            logger.info(f"Created task: {task_id}")
            
            # Start scan
            response = requests.post(
                f"{self.api_url}/scan/{task_id}/start",
                json={'url': options['url'], **options}
            )
            
            if response.status_code != 200:
                raise Exception(f"Failed to start scan: {response.status_code}")
            
            logger.info(f"Scan started for task: {task_id}")
            
            # Wait for scan to complete
            output_lines = []
            while True:
                time.sleep(2)
                
                # Check status
                response = requests.get(f"{self.api_url}/scan/{task_id}/status")
                if response.status_code != 200:
                    break
                
                status_data = response.json()
                status = status_data.get('status')
                
                # Get log
                log_response = requests.get(f"{self.api_url}/scan/{task_id}/log")
                if log_response.status_code == 200:
                    logs = log_response.json().get('log', [])
                    for log_entry in logs:
                        if log_entry.get('message'):
                            output_lines.append(log_entry['message'])
                
                if status == 'terminated':
                    break
            
            # Get results
            response = requests.get(f"{self.api_url}/scan/{task_id}/data")
            if response.status_code == 200:
                data = response.json().get('data', [])
                
                # Extract databases
                databases = []
                for entry in data:
                    if entry.get('type') == 0:  # Database names
                        dbs = entry.get('value', [])
                        if isinstance(dbs, list):
                            databases.extend(dbs)
                
                logger.info(f"✅ Scan completed. Found {len(databases)} databases")
                
                return {
                    'status': 'completed',
                    'output': output_lines,
                    'databases': databases,
                    'error': None
                }
            else:
                return {
                    'status': 'completed',
                    'output': output_lines,
                    'databases': [],
                    'error': None
                }
        
        except Exception as e:
            logger.error(f"API scan error: {e}", exc_info=True)
            return {
                'status': 'failed',
                'error': str(e),
                'output': output_lines if 'output_lines' in locals() else []
            }
    
    def _parse_args_to_options(self, args):
        """Convert command line args to API options dict"""
        options = {}
        i = 0
        while i < len(args):
            arg = args[i]
            
            if arg == '-u' and i + 1 < len(args):
                options['url'] = args[i + 1]
                i += 2
            elif arg == '--batch':
                options['batch'] = True
                i += 1
            elif arg == '--dbs':
                options['getDbs'] = True
                i += 1
            elif arg == '--threads' and i + 1 < len(args):
                options['threads'] = int(args[i + 1])
                i += 2
            elif arg == '--level' and i + 1 < len(args):
                options['level'] = int(args[i + 1])
                i += 2
            elif arg == '--risk' and i + 1 < len(args):
                options['risk'] = int(args[i + 1])
                i += 2
            else:
                i += 1
        
        return options

# Global instance
_sqlmap_api = None

def get_sqlmap_api(sqlmap_path):
    """Get global SQLMapAPIRunner instance"""
    global _sqlmap_api
    if _sqlmap_api is None:
        _sqlmap_api = SQLMapAPIRunner(sqlmap_path)
    return _sqlmap_api
