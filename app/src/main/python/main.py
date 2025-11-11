from flask import Flask, render_template, request, jsonify
import logging
from sqli_scanner import SQLiScanner

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

scanner = SQLiScanner()
scan_history = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'status': 'error', 'message': 'URL gerekli'}), 400
        
        logger.info(f"Scanning: {url}")
        result = scanner.test_url(url)
        
        scan_history.append({'url': url, 'result': result})
        if len(scan_history) > 20:
            scan_history.pop(0)
        
        return jsonify({'status': 'success', 'result': result})
        
    except Exception as e:
        logger.error(f"Scan error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/history')
def history():
    return jsonify({'status': 'success', 'history': scan_history})

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'scanner': 'ready'})

def run():
    app.run(host='0.0.0.0', port=8001, debug=False, threaded=True)

if __name__ == '__main__':
    run()
