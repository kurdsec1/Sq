"""
System Diagnostics for SQLMap Android
Tests Python version, Chaquopy, SQLMap version, and execution methods
"""
import sys
import os
import platform
import logging

logger = logging.getLogger(__name__)

class SystemDiagnostics:
    """Comprehensive system diagnostics"""
    
    def __init__(self):
        self.results = {}
    
    def run_all_diagnostics(self):
        """Run all diagnostic tests"""
        logger.info("🔍 Running system diagnostics...")
        
        self.results = {
            'python': self.check_python(),
            'chaquopy': self.check_chaquopy(),
            'platform': self.check_platform(),
            'sqlmap': self.check_sqlmap(),
            'execution_methods': self.check_execution_methods(),
            'environment': self.check_environment()
        }
        
        return self.results
    
    def check_python(self):
        """Check Python version and implementation"""
        try:
            return {
                'version': sys.version,
                'version_info': {
                    'major': sys.version_info.major,
                    'minor': sys.version_info.minor,
                    'micro': sys.version_info.micro
                },
                'implementation': platform.python_implementation(),
                'compiler': platform.python_compiler(),
                'executable': sys.executable,
                'prefix': sys.prefix,
                'path': sys.path[:5]  # First 5 paths
            }
        except Exception as e:
            return {'error': str(e)}
    
    def check_chaquopy(self):
        """Check if running on Chaquopy and its capabilities"""
        try:
            from com.chaquo.python import Python
            
            platform = Python.getPlatform()
            context = platform.getApplication()
            
            return {
                'available': True,
                'platform': str(platform),
                'package_name': context.getPackageName(),
                'files_dir': context.getFilesDir().getPath(),
                'cache_dir': context.getCacheDir().getPath(),
                'android_version': self._get_android_version(),
                'java_available': self._check_java_bridge()
            }
        except ImportError:
            return {
                'available': False,
                'reason': 'Not running on Android/Chaquopy'
            }
        except Exception as e:
            return {
                'available': False,
                'error': str(e)
            }
    
    def _get_android_version(self):
        """Get Android version"""
        try:
            from java import jclass
            Build = jclass('android.os.Build')
            return {
                'release': Build.VERSION.RELEASE,
                'sdk_int': Build.VERSION.SDK_INT,
                'manufacturer': Build.MANUFACTURER,
                'model': Build.MODEL
            }
        except:
            return None
    
    def _check_java_bridge(self):
        """Check if Java bridge is available"""
        try:
            from java import jclass
            jclass('java.lang.System')
            return True
        except:
            return False
    
    def check_platform(self):
        """Check platform information"""
        try:
            return {
                'system': platform.system(),
                'release': platform.release(),
                'version': platform.version(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'architecture': platform.architecture(),
                'node': platform.node()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def check_sqlmap(self):
        """Check SQLMap availability and version"""
        results = {
            'locations': [],
            'versions': []
        }
        
        # Check common locations
        locations = [
            'sqlmap/sqlmap.py',
            '/data/data/*/files/sqlmap/sqlmap.py',
            '/data/user/0/*/files/sqlmap/sqlmap.py'
        ]
        
        try:
            from com.chaquo.python import Python
            context = Python.getPlatform().getApplication()
            files_dir = context.getFilesDir().getPath()
            locations.insert(0, os.path.join(files_dir, 'sqlmap', 'sqlmap.py'))
        except:
            pass
        
        # Check each location
        for loc in locations:
            if '*' in loc:
                # Glob pattern
                import glob
                for path in glob.glob(loc):
                    if os.path.exists(path):
                        results['locations'].append({
                            'path': path,
                            'exists': True,
                            'size': os.path.getsize(path),
                            'version': self._get_sqlmap_version(path)
                        })
            else:
                if os.path.exists(loc):
                    results['locations'].append({
                        'path': loc,
                        'exists': True,
                        'size': os.path.getsize(loc),
                        'version': self._get_sqlmap_version(loc)
                    })
        
        results['found'] = len(results['locations']) > 0
        
        return results
    
    def _get_sqlmap_version(self, sqlmap_path):
        """Extract SQLMap version from file"""
        try:
            with open(sqlmap_path, 'r') as f:
                for line in f:
                    if 'VERSION' in line and '=' in line:
                        # Try to extract version
                        parts = line.split('=')
                        if len(parts) > 1:
                            version = parts[1].strip().strip('"').strip("'")
                            return version
            return 'unknown'
        except:
            return 'unknown'
    
    def check_execution_methods(self):
        """Check available execution methods"""
        methods = {}
        
        # subprocess
        try:
            import subprocess
            methods['subprocess'] = {
                'available': True,
                'Popen': hasattr(subprocess, 'Popen'),
                'run': hasattr(subprocess, 'run'),
                'call': hasattr(subprocess, 'call')
            }
        except ImportError:
            methods['subprocess'] = {'available': False}
        
        # importlib
        try:
            import importlib.util
            methods['importlib'] = {
                'available': True,
                'spec_from_file_location': hasattr(importlib.util, 'spec_from_file_location'),
                'module_from_spec': hasattr(importlib.util, 'module_from_spec')
            }
        except ImportError:
            methods['importlib'] = {'available': False}
        
        # Java bridge
        try:
            from java import jclass
            methods['java_bridge'] = {
                'available': True,
                'ProcessBuilder': self._check_java_class('java.lang.ProcessBuilder'),
                'Runtime': self._check_java_class('java.lang.Runtime')
            }
        except ImportError:
            methods['java_bridge'] = {'available': False}
        
        # exec/eval
        methods['exec'] = {
            'available': True,
            'compile': 'compile' in dir(__builtins__),
            'exec': 'exec' in dir(__builtins__),
            'eval': 'eval' in dir(__builtins__)
        }
        
        return methods
    
    def _check_java_class(self, class_name):
        """Check if Java class is available"""
        try:
            from java import jclass
            jclass(class_name)
            return True
        except:
            return False
    
    def check_environment(self):
        """Check environment variables"""
        return {
            'PATH': os.environ.get('PATH', '')[:200],
            'PYTHONPATH': os.environ.get('PYTHONPATH', ''),
            'HOME': os.environ.get('HOME', ''),
            'TMPDIR': os.environ.get('TMPDIR', ''),
            'cwd': os.getcwd(),
            'temp_dirs': self._get_temp_dirs()
        }
    
    def _get_temp_dirs(self):
        """Get available temp directories"""
        import tempfile
        return {
            'tempfile.gettempdir': tempfile.gettempdir(),
            'tempfile.mkdtemp': self._test_tempdir()
        }
    
    def _test_tempdir(self):
        """Test if we can create temp dir"""
        try:
            import tempfile
            temp_dir = tempfile.mkdtemp()
            os.rmdir(temp_dir)
            return 'writable'
        except:
            return 'not_writable'
    
    def get_summary(self):
        """Get summary of diagnostics"""
        if not self.results:
            self.run_all_diagnostics()
        
        summary = {
            'python_version': f"{self.results['python']['version_info']['major']}.{self.results['python']['version_info']['minor']}.{self.results['python']['version_info']['micro']}",
            'on_android': self.results['chaquopy']['available'],
            'sqlmap_found': self.results['sqlmap']['found'],
            'execution_methods': {
                'subprocess': self.results['execution_methods']['subprocess']['available'],
                'importlib': self.results['execution_methods']['importlib']['available'],
                'java_bridge': self.results['execution_methods']['java_bridge']['available'],
                'exec': self.results['execution_methods']['exec']['available']
            },
            'recommended_method': self._recommend_method()
        }
        
        return summary
    
    def _recommend_method(self):
        """Recommend best execution method"""
        if not self.results:
            return 'unknown'
        
        # On Android with importlib
        if self.results['chaquopy']['available'] and self.results['execution_methods']['importlib']['available']:
            return 'method_13_direct_import'
        
        # Java bridge available
        if self.results['execution_methods']['java_bridge']['available']:
            return 'method_11_java_processbuilder'
        
        # subprocess available
        if self.results['execution_methods']['subprocess']['available']:
            return 'method_1_subprocess_popen'
        
        # Fallback to simple SQL
        return 'method_9_simple_sql'

# Global instance
_diagnostics = None

def get_diagnostics():
    """Get global diagnostics instance"""
    global _diagnostics
    if _diagnostics is None:
        _diagnostics = SystemDiagnostics()
    return _diagnostics
