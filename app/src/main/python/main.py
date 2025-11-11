"""
SQL Injection Test App - Flask API
"""
from flask import Flask, render_template, request, jsonify
import logging
import json
from sqli_scanner import SQLiScanner

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

# Scanner instance
scanner = SQLiScanner()

# Test history
scan_history = []

@app.route('/')
def index():
    """Ana sayfa"""
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    """SQL injection taraması başlat"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({
                'status': 'error',
                'message': 'URL gerekli'
            }), 400
        
        logger.info(f"Scanning URL: {url}")
        
        # Tarama yap
        result = scanner.test_url(url)
        
        # Geçmişe ekle
        scan_history.append({
            'url': url,
            'result': result
        })
        
        # Sadece son 20 taramayı tut
        if len(scan_history) > 20:
            scan_history.pop(0)
        
        return jsonify({
            'status': 'success',
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Scan error: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/history')
def history():
    """Tarama geçmişi"""
    return jsonify({
        'status': 'success',
        'history': scan_history
    })

@app.route('/health')
def health():
    """Health check"""
    return jsonify({
        'status': 'ok',
        'scanner': 'ready'
    })

def run():
    \"\"\"Flask sunucusunu başlat\"\"\"\n    app.run(host='0.0.0.0', port=8001, debug=False, threaded=True)

if __name__ == '__main__':
    run()
