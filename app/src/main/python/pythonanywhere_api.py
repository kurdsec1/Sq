import requests
import logging

logger = logging.getLogger(__name__)

class PythonAnywhereAPI:
    """Interface to the PythonAnywhere API"""
    
    def __init__(self, username, token):
        """Initialize the PythonAnywhere API client"""
        self.username = username
        self.token = token
        self.base_url = f"https://www.pythonanywhere.com/api/v0/user/{username}"
        self.headers = {
            'Authorization': f'Token {token}'
        }
    
    def get_account_status(self):
        """Get account CPU and quota information"""
        if not self.token:
            return {
                'status': 'not_configured',
                'message': 'API token not configured'
            }
        
        try:
            response = requests.get(
                f"{self.base_url}/cpu/",
                headers=self.headers
            )
            
            if response.status_code == 200:
                cpu_info = response.json()
                
                # Also get disk quota
                quota_response = requests.get(
                    f"{self.base_url}/disk_quota/",
                    headers=self.headers
                )
                
                if quota_response.status_code == 200:
                    quota_info = quota_response.json()
                    return {
                        'status': 'success',
                        'cpu': cpu_info,
                        'quota': quota_info
                    }
                else:
                    return {
                        'status': 'partial',
                        'cpu': cpu_info,
                        'quota_error': f"Failed to get quota info: {quota_response.status_code}"
                    }
            else:
                return {
                    'status': 'error',
                    'message': f"Failed to connect to PythonAnywhere API: {response.status_code}"
                }
        except Exception as e:
            logger.error(f"Error connecting to PythonAnywhere API: {e}")
            return {
                'status': 'error',
                'message': f"Error connecting to PythonAnywhere API: {str(e)}"
            }
    
    def list_files(self, path=None):
        """List files in the specified directory (or home if not specified)"""
        if not self.token:
            return {
                'status': 'not_configured',
                'message': 'API token not configured'
            }
        
        try:
            endpoint = f"{self.base_url}/files/path/"
            if path:
                endpoint += f"{path}/"
            
            response = requests.get(
                endpoint,
                headers=self.headers
            )
            
            if response.status_code == 200:
                return {
                    'status': 'success',
                    'files': response.json()
                }
            else:
                return {
                    'status': 'error',
                    'message': f"Failed to list files: {response.status_code}"
                }
        except Exception as e:
            logger.error(f"Error listing files: {e}")
            return {
                'status': 'error',
                'message': f"Error listing files: {str(e)}"
            }

    def check_sqlmap_installation(self):
        """Check if SQLMap is installed and accessible"""
        try:
            # Use console API to run a command
            response = requests.post(
                f"{self.base_url}/consoles/",
                headers=self.headers,
                json={
                    "executable": "bash",
                    "arguments": "-c 'sqlmap --version'"
                }
            )
            
            if response.status_code == 201:
                console_info = response.json()
                console_id = console_info.get('id')
                
                # Wait a moment for the command to complete
                import time
                time.sleep(2)
                
                # Get console output
                output_response = requests.get(
                    f"{self.base_url}/consoles/{console_id}/get_output/",
                    headers=self.headers
                )
                
                if output_response.status_code == 200:
                    output_data = output_response.json()
                    output = output_data.get('output', '')
                    
                    if 'sqlmap' in output.lower() and 'version' in output.lower():
                        return {
                            'status': 'installed',
                            'version': output.strip()
                        }
                    else:
                        return {
                            'status': 'not_installed',
                            'message': 'SQLMap not found in PATH'
                        }
                
            return {
                'status': 'unknown',
                'message': 'Could not determine SQLMap installation status'
            }
        except Exception as e:
            logger.error(f"Error checking SQLMap installation: {e}")
            return {
                'status': 'error',
                'message': f"Error checking SQLMap installation: {str(e)}"
            }