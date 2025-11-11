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
from sqlmap_installer import SQLMapInstaller
from sqlmap_android_runner import SQLMapAndroidRunner
from system_diagnostics import get_diagnostics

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

@app.route('/test')
def test_page():
    """Render the test menu page"""
    return render_template('test_menu.html')

@app.route('/download')
def download_page():
    """Render the download page"""
    return render_template('download.html')

@app.route('/download_zip')
def download_zip():
    """Download the project as ZIP"""
    try:
        # Try latest versions first
        for version in ['FINAL', 'v5', 'v4', 'v3']:
            zip_path = f'/app/SQLMap-Test-Menu-{version}.zip'
            if os.path.exists(zip_path):
                return send_file(
                    zip_path,
                    as_attachment=True,
                    download_name=f'SQLMap-Test-Menu-{version}.zip',
                    mimetype='application/zip'
                )
        
        return jsonify({
            'status': 'error',
            'message': 'ZIP dosyası bulunamadı'
        }), 404
    except Exception as e:
        logger.error(f"Download error: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/run_sqlmap', methods=['POST'])
def run_sqlmap():
    """Start a new SQLMap scan with the provided parameters"""
    try:
        target_url = request.form.get('target_url')
        additional_params = request.form.get('additional_params', '')
        username = request.form.get('username', 'anonim')
        
        logger.info(f"🎯 Starting SQLMap scan")
        logger.info(f"   Target URL: {target_url}")
        logger.info(f"   Additional params: {additional_params}")
        logger.info(f"   User: {username}")
        
        # Validate input
        if not target_url:
            logger.error("❌ Target URL is missing")
            return jsonify({'status': 'error', 'message': 'Target URL gerekli'}), 400
        
        # Ensure SQLMap is installed
        logger.info("🔍 Checking SQLMap installation...")
        if not sqlmap.ensure_installed():
            logger.error("❌ SQLMap not installed")
            return jsonify({
                'status': 'error',
                'message': 'SQLMap kurulu değil. Önce /install_sqlmap endpoint\'ini çağırın.'
            }), 500
        
        logger.info("✅ SQLMap is ready")
        
        # Create task ID
        task_id = f"task_{int(time.time())}"
        
        # Prepare SQLMap command using wrapper
        try:
            args = ['-u', target_url, '--batch', '--dbs']
            if additional_params:
                args.extend(shlex.split(additional_params))
            
            logger.info(f"📝 Building command with args: {args}")
            command = sqlmap.get_command(args)
            logger.info(f"✅ Command built: {' '.join(command) if isinstance(command, list) else command}")
            
        except Exception as e:
            logger.error(f"❌ Failed to prepare SQLMap command: {e}", exc_info=True)
            return jsonify({
                'status': 'error',
                'message': f'SQLMap komutu hazırlanamadı: {str(e)}'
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
        logger.info(f"📦 Task {task_id} created")
        
        # Start task in background
        logger.info(f"🚀 Starting background thread for task {task_id}")
        thread = threading.Thread(target=_run_task, args=(task_id, command))
        thread.daemon = True
        thread.start()
        
        logger.info(f"✅ Task {task_id} started successfully")
        
        return jsonify({
            'status': 'success',
            'task_id': task_id,
            'message': 'Tarama başlatıldı'
        })
        
    except Exception as e:
        logger.error(f"❌ Unexpected error in run_sqlmap: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': f'Beklenmeyen hata: {str(e)}'
        }), 500

def _run_task(task_id, command):
    """Run SQLMap scan in background"""
    logger.info(f"🔧 _run_task started for task {task_id}")
    logger.info(f"   Command type: {type(command)}")
    logger.info(f"   Command: {command}")
    
    try:
        # Validate task exists
        if task_id not in tasks:
            logger.error(f"❌ Task {task_id} not found in tasks dictionary")
            return
        
        # Check if we should use Android native runner
        use_native = False
        try:
            from com.chaquo.python import Python
            use_native = True
            logger.info("🤖 Detected Android - will use native Python API")
        except ImportError:
            logger.info("💻 Not on Android - will use subprocess")
        
        if use_native:
            # Use Android native runner
            _run_task_native(task_id, command)
        else:
            # Use subprocess
            _run_task_subprocess(task_id, command)
            
    except Exception as e:
        logger.error(f"❌ Unexpected error in _run_task: {e}", exc_info=True)
        if task_id in tasks:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = f'Beklenmeyen hata: {str(e)}'

def _run_task_native(task_id, command):
    """Run SQLMap using native Python API (Android)"""
    logger.info(f"🤖 Running task {task_id} with native Python API")
    
    try:
        if task_id not in tasks:
            return
        
        task = tasks[task_id]
        
        # Get SQLMap path
        sqlmap_path = sqlmap.get_status().get('path')
        if not sqlmap_path or not os.path.exists(sqlmap_path):
            raise Exception("SQLMap not found")
        
        # Extract arguments from command
        if isinstance(command, list):
            args = command[2:]  # Skip python and sqlmap.py
        else:
            # Parse string command
            import shlex
            parts = shlex.split(command)
            args = parts[2:]  # Skip python and sqlmap.py
        
        logger.info(f"Arguments: {args}")
        
        # Create runner
        runner = SQLMapAndroidRunner(sqlmap_path)
        
        # Run SQLMap
        result = runner.run_sqlmap(args)
        
        # Update task
        if task_id in tasks:
            tasks[task_id]['output'] = result.get('output', [])
            tasks[task_id]['databases'] = result.get('databases', [])
            tasks[task_id]['status'] = result.get('status', 'completed')
            tasks[task_id]['progress'] = 100
            
            if result.get('error'):
                tasks[task_id]['error'] = result['error']
            
            logger.info(f"✅ Task {task_id} completed: {result.get('status')}")
            
            # Save to history
            if result.get('status') == 'completed':
                _save_to_history(tasks[task_id])
                
    except Exception as e:
        logger.error(f"❌ Native runner error: {e}", exc_info=True)
        if task_id in tasks:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = str(e)

def _run_task_subprocess(task_id, command):
    """Run SQLMap using subprocess (non-Android)"""
    logger.info(f"💻 Running task {task_id} with subprocess")
    
    try:
        # Start process
        logger.info(f"🚀 Starting subprocess...")
        
        if isinstance(command, list):
            # Android Chaquopy ortamında list command
            logger.info(f"   Using list command (Popen)")
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
        else:
            # Normal string command
            logger.info(f"   Using shell command (Popen with shell=True)")
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
        
        logger.info(f"✅ Process started with PID: {process.pid}")
        
        if task_id in tasks:
            tasks[task_id]['process'] = process
            tasks[task_id]['pid'] = process.pid
        
        # Process output line by line
        line_count = 0
        if process.stdout:
            try:
                logger.info(f"📖 Reading process output...")
                
                for line in iter(process.stdout.readline, ''):
                    if not line:
                        break
                    
                    line_count += 1
                    line = line.strip()
                    
                    if not line:
                        continue
                    
                    # Log every 10th line to avoid spam
                    if line_count % 10 == 0:
                        logger.debug(f"   Line {line_count}: {line[:80]}...")
                    
                    # Store the line
                    if task_id in tasks:
                        tasks[task_id]['output'].append(line)
                        
                        # Extract DBMS type
                        if 'the back-end DBMS is' in line:
                            dbms_match = re.search(r'the back-end DBMS is ([^$]+)', line)
                            if dbms_match:
                                tasks[task_id]['dbms'] = dbms_match.group(1).strip()
                                logger.info(f"   🗄️ DBMS detected: {tasks[task_id]['dbms']}")
                        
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
                                    logger.info(f"   💾 Database found: {db_name}")
                
                logger.info(f"✅ Finished reading output. Total lines: {line_count}")
                
            except Exception as e:
                logger.error(f"❌ Error reading process output: {e}", exc_info=True)
                if task_id in tasks:
                    tasks[task_id]['output'].append(f'[ERROR] Output reading error: {str(e)}')
        
        # Read stderr if any
        if process.stderr:
            stderr_output = process.stderr.read()
            if stderr_output:
                logger.warning(f"⚠️ STDERR output: {stderr_output[:500]}")
                if task_id in tasks:
                    tasks[task_id]['output'].append(f'[STDERR] {stderr_output}')
        
        # Wait for process to complete
        logger.info(f"⏳ Waiting for process to complete...")
        process.wait()
        logger.info(f"✅ Process completed with return code: {process.returncode}")
        
        # Set final status
        if task_id in tasks:
            if process.returncode == 0 or len(tasks[task_id]['databases']) > 0:
                tasks[task_id]['status'] = 'completed'
                tasks[task_id]['progress'] = 100
                logger.info(f"✅ Task {task_id} completed successfully")
                
                # Save to history
                _save_to_history(tasks[task_id])
            else:
                tasks[task_id]['status'] = 'failed'
                tasks[task_id]['error'] = f"Process exited with code {process.returncode}"
                logger.error(f"❌ Task {task_id} failed with code {process.returncode}")
    
    except FileNotFoundError as e:
        logger.error(f"❌ File not found error in task {task_id}: {e}", exc_info=True)
        if task_id in tasks:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = f'Dosya bulunamadı: {str(e)}'
            
    except PermissionError as e:
        logger.error(f"❌ Permission error in task {task_id}: {e}", exc_info=True)
        if task_id in tasks:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = f'İzin hatası: {str(e)}'
            
    except Exception as e:
        logger.error(f"❌ Unexpected error running task {task_id}: {e}", exc_info=True)
        if task_id in tasks:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = f'Beklenmeyen hata: {str(e)}'
            tasks[task_id]['exception_type'] = type(e).__name__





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
    """Check SQLMap installation status"""
    status = sqlmap.get_status()
    return jsonify(status)

@app.route('/diagnostics')
def diagnostics():
    """Get system diagnostics"""
    try:
        diag = get_diagnostics()
        results = diag.run_all_diagnostics()
        return jsonify({
            'status': 'success',
            'diagnostics': results,
            'summary': diag.get_summary()
        })
    except Exception as e:
        logger.error(f"Diagnostics error: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/diagnostics/summary')
def diagnostics_summary():
    """Get diagnostics summary"""
    try:
        diag = get_diagnostics()
        summary = diag.get_summary()
        return jsonify({
            'status': 'success',
            'summary': summary
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/install_sqlmap', methods=['POST'])
def install_sqlmap():
    """Manually trigger SQLMap installation with multiple methods"""
    try:
        method = request.form.get('method', 'all')
        
        installer = SQLMapInstaller()
        
        if method == 'all':
            # Try all methods
            logger.info("🔄 Trying all installation methods...")
            result = installer.install_all_methods()
        elif method == 'assets':
            result = installer.install_from_assets()
        elif method == 'github_zip':
            result = installer.install_from_github_zip()
        elif method == 'codeload':
            result = installer.install_from_codeload()
        elif method == 'git':
            result = installer.install_from_git()
        elif method == 'api':
            result = installer.install_from_github_api()
        elif method == 'stub':
            result = installer.create_minimal_sqlmap()
        else:
            return jsonify({
                'status': 'error',
                'message': f'Unknown method: {method}'
            }), 400
        
        if result.get('status') == 'success':
            # Update wrapper
            sqlmap.sqlmap_path = result.get('path')
            sqlmap.is_ready = True
            
            return jsonify({
                'status': 'success',
                'message': result.get('message', 'SQLMap kuruldu!'),
                'path': result.get('path'),
                'version': 'master',
                'warning': result.get('warning', '')
            })
        else:
            return jsonify({
                'status': 'error',
                'message': result.get('message', 'SQLMap indirilemedi'),
                'attempts': result.get('attempts', [])
            }), 500
            
    except Exception as e:
        logger.error(f"Installation error: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/test_methods', methods=['GET', 'POST'])
def test_methods():
    """Test different SQLMap execution methods"""
    global sqlmap_tester, test_results
    
    try:
        # Get test URL from request or use default
        if request.method == 'POST':
            test_url = request.form.get('test_url', 'http://testphp.vulnweb.com/artists.php?artist=1')
        else:
            test_url = request.args.get('test_url', 'http://testphp.vulnweb.com/artists.php?artist=1')
        
        # Ensure SQLMap is installed
        if not sqlmap.ensure_installed():
            return jsonify({
                'status': 'error',
                'message': 'SQLMap kurulu değil ve indirilemedi'
            }), 500
        
        # Get SQLMap path
        sqlmap_path = sqlmap.get_status()['path']
        if not sqlmap_path:
            return jsonify({
                'status': 'error',
                'message': 'SQLMap yolu bulunamadı'
            }), 500
        
        logger.info(f"🧪 Testing SQLMap methods with URL: {test_url}")
        logger.info(f"📁 SQLMap path: {sqlmap_path}")
        
        # Create tester
        sqlmap_tester = SQLMapTester(sqlmap_path)
        
        # Run tests in background
        def run_tests():
            global test_results
            test_results = sqlmap_tester.test_all_methods(test_url)
            logger.info("✅ All tests completed!")
        
        thread = threading.Thread(target=run_tests)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'status': 'running',
            'message': 'Testler başlatıldı. Sonuçlar için /test_results endpoint\'ini kullanın.',
            'test_url': test_url,
            'sqlmap_path': sqlmap_path
        })
        
    except Exception as e:
        logger.error(f"Test error: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/test_results')
def get_test_results():
    """Get test results"""
    global test_results, sqlmap_tester
    
    if not test_results:
        return jsonify({
            'status': 'no_results',
            'message': 'Henüz test sonucu yok. Önce /test_methods endpoint\'ini çağırın.'
        })
    
    # Get working methods
    working_methods = []
    failed_methods = []
    
    for method_id, result in test_results.items():
        if result['status'] == 'success':
            working_methods.append({
                'id': method_id,
                'name': result['name'],
                'execution_time': result['execution_time'],
                'command': result['command'],
                'output_preview': result['output'][:500] if result['output'] else ''
            })
        else:
            failed_methods.append({
                'id': method_id,
                'name': result['name'],
                'status': result['status'],
                'error': result.get('error', 'Unknown error'),
                'command': result['command']
            })
    
    # Sort working methods by execution time
    working_methods.sort(key=lambda x: x['execution_time'])
    
    return jsonify({
        'status': 'completed',
        'total_methods': len(test_results),
        'working_methods_count': len(working_methods),
        'failed_methods_count': len(failed_methods),
        'working_methods': working_methods,
        'failed_methods': failed_methods,
        'best_method': working_methods[0] if working_methods else None,
        'recommendation': working_methods[0]['name'] if working_methods else 'Hiçbir yöntem çalışmadı'
    })

@app.route('/test_result/<method_id>')
def get_test_result_detail(method_id):
    """Get detailed result for a specific test method"""
    global test_results
    
    if method_id not in test_results:
        return jsonify({
            'status': 'not_found',
            'message': f'Method {method_id} bulunamadı'
        }), 404
    
    result = test_results[method_id]
    
    return jsonify({
        'status': 'success',
        'method': result
    })

@app.route('/run_sqlmap_with_method', methods=['POST'])
def run_sqlmap_with_method():
    """Run SQLMap using a specific tested method"""
    target_url = request.form.get('target_url')
    method_id = request.form.get('method_id', 'method_1')
    additional_params = request.form.get('additional_params', '')
    
    if not target_url:
        return jsonify({'status': 'error', 'message': 'Target URL gerekli'}), 400
    
    try:
        # Get the command from test results
        global test_results
        
        if method_id not in test_results:
            return jsonify({
                'status': 'error',
                'message': f'Method {method_id} test edilmemiş. Önce /test_methods çağırın.'
            }), 400
        
        if test_results[method_id]['status'] != 'success':
            return jsonify({
                'status': 'error',
                'message': f'Method {method_id} çalışmıyor. Başka bir method deneyin.'
            }), 400
        
        # Create task
        task_id = f"task_{int(time.time())}"
        
        # Build command based on method
        args = ['-u', target_url, '--batch', '--dbs']
        if additional_params:
            args.extend(shlex.split(additional_params))
        
        command = sqlmap.get_command(args)
        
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
            'method_used': method_id,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        tasks[task_id] = task
        
        # Start in background
        thread = threading.Thread(target=_run_task, args=(task_id, command))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'status': 'success',
            'task_id': task_id,
            'method_used': test_results[method_id]['name']
        })
        
    except Exception as e:
        logger.error(f"Error running SQLMap: {e}")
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