"""
SQLMap Java Bridge
Uses Java ProcessBuilder to run SQLMap (Termux-like approach)
"""
import os
import sys
import logging
import time

logger = logging.getLogger(__name__)

class SQLMapJavaBridge:
    """Run SQLMap using Java ProcessBuilder"""
    
    def __init__(self, sqlmap_path):
        self.sqlmap_path = sqlmap_path
        self.sqlmap_dir = os.path.dirname(sqlmap_path)
        
    def run_with_java_process(self, args):
        """
        Run SQLMap using Java ProcessBuilder
        This bypasses Chaquopy subprocess limitations
        """
        try:
            from java import jclass
            
            # Get Java classes
            ProcessBuilder = jclass('java.lang.ProcessBuilder')
            File = jclass('java.io.File')
            BufferedReader = jclass('java.io.BufferedReader')
            InputStreamReader = jclass('java.io.InputStreamReader')
            
            # Get python binary path
            python_bin = sys.executable
            logger.info(f"Python binary: {python_bin}")
            logger.info(f"SQLMap path: {self.sqlmap_path}")
            
            # Build command
            command = [python_bin, self.sqlmap_path] + args
            logger.info(f"Command: {command}")
            
            # Create ProcessBuilder
            pb = ProcessBuilder(command)
            pb.directory(File(self.sqlmap_dir))
            pb.redirectErrorStream(True)
            
            # Start process
            logger.info("Starting Java process...")
            process = pb.start()
            
            # Read output
            reader = BufferedReader(InputStreamReader(process.getInputStream()))
            output_lines = []
            
            line = reader.readLine()
            timeout = 60
            start_time = time.time()
            
            while line is not None:
                if time.time() - start_time > timeout:
                    process.destroy()
                    break
                
                output_lines.append(str(line))
                logger.debug(f"Output: {line}")
                line = reader.readLine()
            
            # Wait for process
            exit_code = process.waitFor()
            reader.close()
            
            logger.info(f"Process completed with exit code: {exit_code}")
            
            return {
                'status': 'completed' if exit_code == 0 else 'failed',
                'exit_code': exit_code,
                'output': output_lines,
                'error': None if exit_code == 0 else f'Exit code: {exit_code}'
            }
            
        except Exception as e:
            logger.error(f"Java bridge error: {e}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'output': []
            }
    
    def run_with_runtime_exec(self, args):
        """
        Alternative: Use Runtime.exec()
        """
        try:
            from java import jclass
            
            Runtime = jclass('java.lang.Runtime')
            BufferedReader = jclass('java.io.BufferedReader')
            InputStreamReader = jclass('java.io.InputStreamReader')
            
            # Build command string
            python_bin = sys.executable
            command = f'{python_bin} {self.sqlmap_path} {" ".join(args)}'
            logger.info(f"Runtime.exec command: {command}")
            
            # Execute
            runtime = Runtime.getRuntime()
            process = runtime.exec(command)
            
            # Read output
            reader = BufferedReader(InputStreamReader(process.getInputStream()))
            output_lines = []
            
            line = reader.readLine()
            while line is not None:
                output_lines.append(str(line))
                line = reader.readLine()
            
            exit_code = process.waitFor()
            reader.close()
            
            return {
                'status': 'completed' if exit_code == 0 else 'failed',
                'exit_code': exit_code,
                'output': output_lines,
                'error': None if exit_code == 0 else f'Exit code: {exit_code}'
            }
            
        except Exception as e:
            logger.error(f"Runtime.exec error: {e}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'output': []
            }
