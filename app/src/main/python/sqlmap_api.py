import os
import time
import re
import json
import subprocess
import threading
import logging
import shlex
import tempfile
from datetime import datetime

logger = logging.getLogger(__name__)

class SQLMapController:
    def __init__(self):
        """Initialize the SQLMap controller"""
        self.tasks = {}
        self.scan_results = {}
        self.sqlmap_cmd = self._get_sqlmap_command()
        
        # Check if SQLMap is installed and available
        try:
            if isinstance(self.sqlmap_cmd, list):
                proc = subprocess.run(self.sqlmap_cmd + ['--version'], capture_output=True, text=True, timeout=5)
            else:
                proc = subprocess.run([self.sqlmap_cmd, '--version'], capture_output=True, text=True, timeout=5)
            logger.info(f"SQLMap version: {proc.stdout.strip()}")
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            logger.warning(f"SQLMap check failed: {e}. Will be available after first download.")
    
    def _get_sqlmap_command(self):
        """Get the appropriate SQLMap command for the environment"""
        import sys
        
        # Android Chaquopy ortamında SQLMap'i Python scripti olarak çalıştır
        if 'chaquopy' in sys.executable or 'android' in sys.platform.lower():
            # Android'de SQLMap'in yolunu kontrol et
            sqlmap_script = os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'files', 'sqlmap', 'sqlmap.py')
            if not os.path.exists(sqlmap_script):
                # Alternatif yol: internal storage
                sqlmap_script = 'sqlmap/sqlmap.py'
            return [sys.executable, sqlmap_script]
        
        # Normal ortamda sqlmap komutu
        return 'sqlmap'
    
    def start_scan(self, target_url, additional_params=''):
        """Start a new SQLMap scan"""
        task_id = f"task_{int(time.time())}"
        
        # Parse and validate additional parameters
        params = self._parse_additional_params(additional_params)
        
        # Prepare SQLMap command with proper command structure
        if isinstance(self.sqlmap_cmd, list):
            base_cmd = self.sqlmap_cmd + ['-u', target_url, '--batch', '--output-dir=output']
        else:
            base_cmd = [self.sqlmap_cmd, '-u', target_url, '--batch', '--output-dir=output']
        full_cmd = base_cmd + params
        
        self.tasks[task_id] = {
            'status': 'running',
            'progress': 0,
            'output': '',
            'command': ' '.join(shlex.quote(x) for x in full_cmd),
            'process': None,
            'target_url': target_url,
            'additional_params': additional_params,
            'start_time': datetime.now(),
            'databases': [],
            'current_db': None,
            'current_table': None
        }
        
        # Start SQLMap in a separate thread
        thread = threading.Thread(
            target=self._run_sqlmap_process,
            args=(task_id, full_cmd)
        )
        thread.daemon = True
        thread.start()
        
        return task_id
    
    def _run_sqlmap_process(self, task_id, command):
        """Run the SQLMap process and capture output"""
        logger.debug(f"Running command: {' '.join(command)}")
        
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        self.tasks[task_id]['process'] = process
        
        output = []
        db_found = False
        databases = []
        
        for line in iter(process.stdout.readline, ''):
            output.append(line)
            self.tasks[task_id]['output'] = ''.join(output)
            
            # Update progress
            if 'the faster' in line:
                self.tasks[task_id]['progress'] = 1
            elif 'testing ' in line and ' for SQL injection' in line:
                self.tasks[task_id]['progress'] = 10
            elif 'heuristic test' in line:
                self.tasks[task_id]['progress'] = 20
            elif 'testing with ' in line:
                self.tasks[task_id]['progress'] = 40
            elif 'the back-end DBMS is' in line:
                self.tasks[task_id]['progress'] = 60
            elif 'fetching database names' in line:
                self.tasks[task_id]['progress'] = 80
            
            # Extract databases
            if 'available databases' in line:
                db_found = True
            elif db_found and line.strip().startswith('['):
                db_match = re.search(r'\[\*\] (.*)', line)
                if db_match:
                    databases.append(db_match.group(1).strip())
        
        process.wait()
        
        if process.returncode == 0:
            self.tasks[task_id]['status'] = 'completed'
            self.tasks[task_id]['progress'] = 100
            self.tasks[task_id]['databases'] = databases
        else:
            self.tasks[task_id]['status'] = 'failed'
        
        logger.debug(f"SQLMap process for task {task_id} completed with code {process.returncode}")
    
    def get_scan_status(self, task_id):
        """Get the current status of a scan"""
        if task_id not in self.tasks:
            return 'not_found', 0, 'Task not found', '', []
        
        task = self.tasks[task_id]
        return (
            task['status'],
            task['progress'],
            task['output'],
            task['command'],
            task['databases']
        )
    
    def get_tables(self, task_id, db_name):
        """Get tables for a specific database"""
        if task_id not in self.tasks:
            return [], 'Task not found', ''
        
        task = self.tasks[task_id]
        target_url = task['target_url']
        additional_params = task['additional_params']
        
        # Parse and validate additional parameters
        params = self._parse_additional_params(additional_params)
        
        # Prepare SQLMap command for getting tables
        if isinstance(self.sqlmap_cmd, list):
            cmd = self.sqlmap_cmd + ['-u', target_url, '--batch', '--output-dir=output', '--tables', '-D', db_name] + params
        else:
            cmd = [self.sqlmap_cmd, '-u', target_url, '--batch', '--output-dir=output', '--tables', '-D', db_name] + params
        
        command_str = ' '.join(shlex.quote(x) for x in cmd)
        
        logger.debug(f"Getting tables with command: {command_str}")
        
        # Run SQLMap to get tables
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        output = []
        tables_found = False
        tables = []
        
        for line in iter(process.stdout.readline, ''):
            output.append(line)
            
            # Extract tables
            if f"tables for database: '{db_name}'" in line.lower():
                tables_found = True
            elif tables_found and line.strip().startswith('['):
                table_match = re.search(r'\[\*\] (.*)', line)
                if table_match:
                    tables.append(table_match.group(1).strip())
        
        process.wait()
        
        # Store the current database
        self.tasks[task_id]['current_db'] = db_name
        
        # Update task with tables if successful
        if process.returncode == 0 and tables:
            if 'db_tables' not in self.tasks[task_id]:
                self.tasks[task_id]['db_tables'] = {}
            self.tasks[task_id]['db_tables'][db_name] = tables
        
        return tables, ''.join(output), command_str
    
    def get_columns(self, task_id, db_name, table_name):
        """Get columns for a specific table"""
        if task_id not in self.tasks:
            return [], 'Task not found', ''
        
        task = self.tasks[task_id]
        target_url = task['target_url']
        additional_params = task['additional_params']
        
        # Parse and validate additional parameters
        params = self._parse_additional_params(additional_params)
        
        # Prepare SQLMap command for getting columns
        if isinstance(self.sqlmap_cmd, list):
            cmd = self.sqlmap_cmd + ['-u', target_url, '--batch', '--output-dir=output', '--columns', '-D', db_name, '-T', table_name] + params
        else:
            cmd = [self.sqlmap_cmd, '-u', target_url, '--batch', '--output-dir=output', '--columns', '-D', db_name, '-T', table_name] + params
        
        command_str = ' '.join(shlex.quote(x) for x in cmd)
        
        logger.debug(f"Getting columns with command: {command_str}")
        
        # Run SQLMap to get columns
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        output = []
        columns_found = False
        columns = []
        
        for line in iter(process.stdout.readline, ''):
            output.append(line)
            
            # Extract columns
            if "columns for table" in line.lower() and table_name.lower() in line.lower():
                columns_found = True
            elif columns_found and line.strip().startswith('['):
                column_match = re.search(r'\[\*\] (.*)', line)
                if column_match:
                    column_info = column_match.group(1).strip()
                    column_parts = column_info.split(' ')
                    if len(column_parts) >= 1:
                        column_name = column_parts[0]
                        columns.append(column_name)
        
        process.wait()
        
        # Store the current table
        self.tasks[task_id]['current_table'] = table_name
        
        # Update task with columns if successful
        if process.returncode == 0 and columns:
            if 'table_columns' not in self.tasks[task_id]:
                self.tasks[task_id]['table_columns'] = {}
            self.tasks[task_id]['table_columns'][f"{db_name}.{table_name}"] = columns
        
        return columns, ''.join(output), command_str
    
    def dump_data(self, task_id, db_name, table_name, columns):
        """Dump data from selected columns"""
        if task_id not in self.tasks:
            return '', 'Task not found', ''
        
        task = self.tasks[task_id]
        target_url = task['target_url']
        additional_params = task['additional_params']
        
        # Parse and validate additional parameters
        params = self._parse_additional_params(additional_params)
        
        # Prepare column specification
        if isinstance(columns, list):
            column_spec = ','.join(columns)
        else:
            column_spec = str(columns)
        
        # Prepare SQLMap command for dumping data
        if isinstance(self.sqlmap_cmd, list):
            cmd = self.sqlmap_cmd + ['-u', target_url, '--batch', '--output-dir=output', '--dump', '-D', db_name, '-T', table_name, '-C', column_spec] + params
        else:
            cmd = [self.sqlmap_cmd, '-u', target_url, '--batch', '--output-dir=output', '--dump', '-D', db_name, '-T', table_name, '-C', column_spec] + params
        
        command_str = ' '.join(shlex.quote(x) for x in cmd)
        
        logger.debug(f"Dumping data with command: {command_str}")
        
        # Run SQLMap to dump data
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        output = []
        
        for line in iter(process.stdout.readline, ''):
            output.append(line)
        
        process.wait()
        
        dump_output = ''.join(output)
        
        # Store dump result if successful
        if process.returncode == 0:
            if 'dump_results' not in self.tasks[task_id]:
                self.tasks[task_id]['dump_results'] = {}
            self.tasks[task_id]['dump_results'][f"{db_name}.{table_name}"] = dump_output
        
        return dump_output, dump_output, command_str
    
    def generate_result_file(self, task_id, db_name, table_name):
        """Generate a downloadable result file"""
        if task_id not in self.tasks:
            return None
        
        task = self.tasks[task_id]
        
        # Create result data
        result_data = {
            'task_id': task_id,
            'target_url': task['target_url'],
            'database': db_name,
            'table': table_name,
            'start_time': task['start_time'].isoformat(),
            'command': task['command'],
            'output': task.get('output', ''),
            'dump_data': task.get('dump_results', {}).get(f"{db_name}.{table_name}", '')
        }
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(result_data, temp_file, indent=2)
        temp_file.close()
        
        return temp_file.name
    
    def _parse_additional_params(self, additional_params):
        """Parse and validate additional SQLMap parameters"""
        if not additional_params:
            return []
        
        try:
            # Split parameters while respecting quotes
            params = shlex.split(additional_params)
            
            # Filter out potentially dangerous parameters
            allowed_params = [
                '--level', '--risk', '--threads', '--timeout', '--retries',
                '--delay', '--time-sec', '--union-cols', '--union-char',
                '--technique', '--dbms', '--os', '--prefix', '--suffix',
                '--cookie', '--user-agent', '--random-agent', '--headers',
                '--proxy', '--tor', '--check-tor', '--force-ssl'
            ]
            
            filtered_params = []
            skip_next = False
            
            for i, param in enumerate(params):
                if skip_next:
                    skip_next = False
                    continue
                
                if param.startswith('--'):
                    param_name = param.split('=')[0]
                    if param_name in allowed_params:
                        filtered_params.append(param)
                        # If parameter has no value and next item is value
                        if '=' not in param and i + 1 < len(params) and not params[i + 1].startswith('--'):
                            filtered_params.append(params[i + 1])
                            skip_next = True
            
            return filtered_params
            
        except ValueError as e:
            logger.warning(f"Error parsing additional parameters: {e}")
            return []
    
    def _parse_table_row(self, row):
        """Parse a table row from SQLMap output"""
        # Remove outer pipes and split by pipe
        if not row or not row.strip().startswith('|'):
            return []
        
        clean_row = row.strip()[1:-1]  # Remove outer pipes
        cells = [cell.strip() for cell in clean_row.split('|')]
        return cells