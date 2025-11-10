from flask import Flask, render_template, request, jsonify, send_file, session
import subprocess
import threading
import time
import os
import re
import shlex
import platform
import logging
import json
import sys
from datetime import datetime
from sqlmap_wrapper import SQLMapWrapper
from test_sqlmap_methods import SQLMapTester

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False
app.secret_key = os.environ.get("SESSION_SECRET", "sqlmap_secure_key")

# SQLMap Wrapper
sqlmap = SQLMapWrapper()

# SQLMap Tester
sqlmap_tester = None

# Global değişkenler
tasks = {}
test_results = {}

# Kullanıcı tarama geçmişi
HISTORY_FILE = "scan_history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

@app.route('/')
def index():
    """Render the main application page"""
    return render_template('index.html')

@app.route('/run_sqlmap', methods=['POST'])
def run_sqlmap():
    """Start a new SQLMap scan with the provided parameters"""
    target_url = request.form.get('target_url')
    additional_params = request.form.get('additional_params', '')
    username = request.form.get('username', 'anonim')
    
    logger.debug(f"Running SQLMap against {target_url} with params: {additional_params}")
    
    # Validate input
    if not target_url:
        return jsonify({'status': 'error', 'message': 'Target URL is required'}), 400
    
    # Create task ID
    task_id = f"task_{int(time.time())}"
    
    # Prepare SQLMap command using wrapper
    try:
        args = ['-u', target_url, '--batch', '--dbs']
        if additional_params:
            args.extend(shlex.split(additional_params))
        
        command = sqlmap.get_command(args)
    except Exception as e:
        logger.error(f"Failed to prepare SQLMap command: {e}")
        return jsonify({
            'status': 'error',
            'message': f'SQLMap hazırlanamadı: {str(e)}'
        }), 500
    
    # Create task object
    task = {
        'id': task_id,
        'target_url': target_url,
        'command': command,
        'start_time': time.time(),
        'status': 'running',
        'progress': 0,
        'output': [],
        'databases': [],
        'dbms': None,
        'additional_params': additional_params,
        'username': username,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Store task
    tasks[task_id] = task
    
    # Start task in background
    thread = threading.Thread(target=_run_task, args=(task_id, command))
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'status': 'success',
        'task_id': task_id
    })

def _run_task(task_id, command):
    """Run SQLMap scan in background"""
    logger.debug(f"Starting task {task_id} with command: {command}")
    
    import sys
    try:
        if isinstance(command, list):
            # Android Chaquopy ortamında list command
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
        else:
            # Normal string command
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
        
        if task_id in tasks:
            tasks[task_id]['process'] = process
        
        # Process output line by line
        if process.stdout:
            try:
                for line in iter(process.stdout.readline, ''):
                    if not line:
                        break
                        
                    line = line.strip()
                    if not line:
                        continue
                        
                    # Store the line
                    if task_id in tasks:
                        tasks[task_id]['output'].append(line)
                        
                        # Extract DBMS type
                        if 'the back-end DBMS is' in line:
                            dbms_match = re.search(r'the back-end DBMS is ([^$]+)', line)
                            if dbms_match:
                                tasks[task_id]['dbms'] = dbms_match.group(1).strip()
                        
                        # Update progress
                        if 'the faster' in line:
                            tasks[task_id]['progress'] = 5
                        elif 'testing ' in line and ' for SQL injection' in line:
                            tasks[task_id]['progress'] = 15
                        elif 'heuristic test' in line:
                            tasks[task_id]['progress'] = 30
                        elif 'testing with ' in line:
                            tasks[task_id]['progress'] = 50
                        elif 'the back-end DBMS is' in line:
                            tasks[task_id]['progress'] = 70
                        elif 'fetching database names' in line:
                            tasks[task_id]['progress'] = 85
                        
                        # Extract databases (filtering system messages)
                        if '[*]' in line and 'available databases' not in line and 'starting @' not in line and 'ending @' not in line and not line.startswith('[*] starting') and not line.startswith('[*] ending'):
                            db_match = re.search(r'\[\*\] (.*)', line)
                            if db_match:
                                db_name = db_match.group(1).strip()
                                if db_name and db_name not in tasks[task_id]['databases']:
                                    tasks[task_id]['databases'].append(db_name)
            except Exception as e:
                logger.error(f"Error reading process output: {e}")
                if task_id in tasks:
                    tasks[task_id]['output'].append(f'[ERROR] Output reading error: {str(e)}')
        
        # Set final status
        if task_id in tasks:
            process.wait()
            if process.returncode == 0:
                tasks[task_id]['status'] = 'completed'
                tasks[task_id]['progress'] = 100
                
                # Save to history
                _save_to_history(tasks[task_id])
            else:
                tasks[task_id]['status'] = 'failed'
                tasks[task_id]['error'] = f"Process exited with code {process.returncode}"
    
    except Exception as e:
        logger.error(f"Error running task {task_id}: {str(e)}")
        if task_id in tasks:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = str(e)





def _save_to_history(task):
    """Tarama geçmişine kaydet"""
    history = load_history()
    
    # Kullanıcı adını al
    username = task.get('username', 'anonim')
    
    # Bu kullanıcı için geçmiş yoksa oluştur
    if username not in history:
        history[username] = {
            'successful_scans': [],
            'failed_scans': []
        }
    
    # Tarama bilgisini hazırla
    scan_info = {
        'target_url': task['target_url'],
        'timestamp': task.get('timestamp', datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        'dbms': task.get('dbms', 'Bilinmiyor'),
        'databases': len(task.get('databases', [])),
        'task_id': task['id']
    }
    
    # Aynı URL zaten var mı kontrol et
    def url_exists_in_list(url, scan_list):
        for scan in scan_list:
            if scan['target_url'] == url:
                return True
        return False
    
    # Veritabanı bulunduysa başarılı, aksi takdirde başarısız olarak ekle
    if task.get('databases', []):
        # URL zaten varsa ekleme
        if not url_exists_in_list(task['target_url'], history[username]['successful_scans']):
            history[username]['successful_scans'].append(scan_info)
    else:
        # URL zaten varsa ekleme
        if not url_exists_in_list(task['target_url'], history[username]['failed_scans']):
            history[username]['failed_scans'].append(scan_info)
    
    # Geçmişi kaydet
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving history: {e}")

@app.route('/task_status/<task_id>')
def task_status(task_id):
    """Get status of a running task"""
    if task_id not in tasks:
        return jsonify({'status': 'not_found'}), 404
    
    task = tasks[task_id]
    return jsonify({
        'status': task['status'],
        'progress': task['progress'],
        'output': task['output'],
        'databases': task['databases'],
        'dbms': task.get('dbms'),
        'command': task['command']
    })

@app.route('/get_tables/<task_id>/<db_name>')
def get_tables(task_id, db_name):
    """Get tables for a specific database"""
    if task_id not in tasks:
        return jsonify({'error': 'Task not found'}), 404
    
    task = tasks[task_id]
    target_url = task['target_url']
    additional_params = task['additional_params']
    
    try:
        args = ['-u', target_url, '--batch', '--tables', '-D', db_name]
        if additional_params:
            args.extend(shlex.split(additional_params))
        
        command = sqlmap.get_command(args)
        process = subprocess.run(command, capture_output=True, text=True, timeout=60)
        
        tables = []
        for line in process.stdout.split('\n'):
            if '[*]' in line and 'starting @' not in line and 'ending @' not in line:
                table_match = re.search(r'\[\*\] (.*)', line)
                if table_match:
                    table_name = table_match.group(1).strip()
                    if table_name and table_name not in tables:
                        tables.append(table_name)
        
        return jsonify({'tables': tables})
        
    except Exception as e:
        logger.error(f"Error getting tables: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/get_columns/<task_id>/<db_name>/<table_name>')
def get_columns(task_id, db_name, table_name):
    """Get columns for a specific table"""
    if task_id not in tasks:
        return jsonify({'error': 'Task not found'}), 404
    
    task = tasks[task_id]
    target_url = task['target_url']
    additional_params = task['additional_params']
    
    try:
        args = ['-u', target_url, '--batch', '--columns', '-D', db_name, '-T', table_name]
        if additional_params:
            args.extend(shlex.split(additional_params))
        
        command = sqlmap.get_command(args)
        process = subprocess.run(command, capture_output=True, text=True, timeout=60)
        
        columns = []
        for line in process.stdout.split('\n'):
            if '[*]' in line and 'starting @' not in line and 'ending @' not in line:
                column_match = re.search(r'\[\*\] (.*)', line)
                if column_match:
                    column_info = column_match.group(1).strip()
                    column_parts = column_info.split(' ')
                    if len(column_parts) >= 1:
                        column_name = column_parts[0]
                        columns.append(column_name)
        
        return jsonify({'columns': columns})
        
    except Exception as e:
        logger.error(f"Error getting columns: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/dump_data', methods=['POST'])
def dump_data():
    """Dump data from selected columns"""
    task_id = request.form.get('task_id')
    db_name = request.form.get('db_name')
    table_name = request.form.get('table_name')
    columns = request.form.getlist('columns[]')
    
    if task_id not in tasks:
        return jsonify({'error': 'Task not found'}), 404
    
    task = tasks[task_id]
    target_url = task['target_url']
    additional_params = task['additional_params']
    
    try:
        args = ['-u', target_url, '--batch', '--dump', '-D', db_name, '-T', table_name, '-C', ','.join(columns)]
        if additional_params:
            args.extend(shlex.split(additional_params))
        
        command = sqlmap.get_command(args)
        process = subprocess.run(command, capture_output=True, text=True, timeout=120)
        
        return jsonify({'data': process.stdout})
        
    except Exception as e:
        logger.error(f"Error dumping data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download_result/<task_id>/<db_name>/<table_name>')
def download_result(task_id, db_name, table_name):
    """Generate and download result file"""
    if task_id not in tasks:
        return jsonify({'error': 'Task not found'}), 404
    
    try:
        import tempfile
        import json
        
        task = tasks[task_id]
        result_data = {
            'task_id': task_id,
            'target_url': task['target_url'],
            'database': db_name,
            'table': table_name,
            'timestamp': task['timestamp'],
            'dbms': task.get('dbms', 'Unknown'),
            'status': task['status']
        }
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(result_data, temp_file, indent=2)
        temp_file.close()
        
        return send_file(temp_file.name, as_attachment=True, 
                        download_name=f'{db_name}_{table_name}_result.json')
        
    except Exception as e:
        logger.error(f"Error generating download: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/check_sqlmap')
def check_sqlmap():
    """Check if SQLMap is installed and ready"""
    try:
        status = sqlmap.get_status()
        return jsonify(status)
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/install_sqlmap', methods=['POST'])
def install_sqlmap():
    """Manually trigger SQLMap installation"""
    try:
        if sqlmap.ensure_installed():
            status = sqlmap.get_status()
            return jsonify({
                'status': 'success',
                'message': 'SQLMap kuruldu!',
                **status
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'SQLMap indirilemedi'
            }), 500
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    # Initialize SQLMap on startup
    logger.info("🚀 Flask sunucusu başlatılıyor...")
    logger.info("🔍 SQLMap kontrol ediliyor...")
    sqlmap.ensure_installed()
    logger.info("✅ Hazır!")
    app.run(host='0.0.0.0', port=5000, debug=True)