"""
SQLMap Isolated Runner - Argparse Conflict Fix
Runs SQLMap in completely isolated environment
"""
import os
import sys
import subprocess
import logging

logger = logging.getLogger(__name__)

class SQLMapIsolated:
    """Run SQLMap in isolated Python subprocess"""
    
    def __init__(self, sqlmap_path):
        self.sqlmap_path = sqlmap_path
        self.sqlmap_dir = os.path.dirname(sqlmap_path) if sqlmap_path else None
    
    def run(self, args):
        """
        Run SQLMap with complete isolation using Python subprocess
        This avoids argparse conflicts by running in separate interpreter
        
        Args:
            args: List like ['-u', 'http://...', '--batch', '--dbs']
        
        Returns:
            dict with status, output, databases
        """
        if not self.sqlmap_path or not os.path.exists(self.sqlmap_path):
            return {
                'status': 'error',
                'error': 'SQLMap not available',
                'output': []
            }
        
        logger.info(f"Running SQLMap isolated with args: {args}")
        
        # Create a wrapper script that runs SQLMap
        wrapper_code = f'''
import sys
import os

# Change to SQLMap directory
os.chdir(r"{self.sqlmap_dir}")
sys.path.insert(0, r"{self.sqlmap_dir}")

# Set arguments
sys.argv = ['sqlmap.py'] + {args}

# Execute SQLMap
with open(r"{self.sqlmap_path}", 'r', encoding='utf-8') as f:
    code = f.read()

exec_globals = {{
    '__name__': '__main__',
    '__file__': r"{self.sqlmap_path}",
    '__builtins__': __builtins__
}}

exec(code, exec_globals)
'''
        
        try:
            # Run Python with wrapper code
            result = subprocess.run(
                [sys.executable, '-c', wrapper_code],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            output_lines = result.stdout.split('\n') if result.stdout else []
            
            # Parse databases
            databases = []
            for line in output_lines:
                if '[*]' in line and 'available databases' not in line.lower():
                    if line.strip().startswith('[*]'):
                        db = line.strip()[3:].strip()
                        if db and db not in databases:
                            databases.append(db)
            
            if result.returncode == 0:
                logger.info(f"✅ SQLMap completed successfully")
                return {
                    'status': 'completed',
                    'output': output_lines,
                    'databases': databases,
                    'error': None
                }
            else:
                logger.error(f"SQLMap failed with code: {result.returncode}")
                return {
                    'status': 'failed',
                    'error': f"Exit code: {result.returncode}",
                    'output': output_lines + result.stderr.split('\n') if result.stderr else output_lines
                }
        
        except subprocess.TimeoutExpired:
            return {
                'status': 'failed',
                'error': 'Timeout after 120 seconds',
                'output': []
            }
        except Exception as e:
            logger.error(f"SQLMap execution error: {e}", exc_info=True)
            return {
                'status': 'failed',
                'error': str(e),
                'output': []
            }
