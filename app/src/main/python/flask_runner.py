"""
Flask runner for Android
Simple Flask server starter for Chaquopy environment
"""
import threading
import time
import logging
from main import app

logger = logging.getLogger(__name__)

def start_flask_server():
    """Start Flask server in background thread"""
    try:
        logger.info("Starting Flask server on port 5000")
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except Exception as e:
        logger.error(f"Error starting Flask server: {e}")

def run_server():
    """Main function to start the server"""
    server_thread = threading.Thread(target=start_flask_server)
    server_thread.daemon = True
    server_thread.start()
    logger.info("Flask server started in background thread")
    return server_thread

if __name__ == '__main__':
    run_server()
    # Keep the main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server stopped by user")