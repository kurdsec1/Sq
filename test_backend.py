#!/usr/bin/env python3
"""
Backend Test Script
Tests Flask backend endpoints
"""
import requests
import time
import json

BASE_URL = "http://localhost:5000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_health():
    """Test if server is running"""
    print_section("🏥 Health Check")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Server is running!")
            return True
        else:
            print("❌ Server responded but with error")
            return False
    except Exception as e:
        print(f"❌ Server is not accessible: {e}")
        return False

def test_check_sqlmap():
    """Test SQLMap status check"""
    print_section("🔍 SQLMap Status Check")
    try:
        response = requests.get(f"{BASE_URL}/check_sqlmap")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if data.get('installed'):
            print("✅ SQLMap is installed!")
            print(f"   Path: {data.get('path')}")
            print(f"   Version: {data.get('version')}")
            return True
        else:
            print("⚠️ SQLMap is not installed")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_install_sqlmap():
    """Test SQLMap installation"""
    print_section("📥 SQLMap Installation Test")
    try:
        response = requests.post(f"{BASE_URL}/install_sqlmap")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if data.get('status') == 'success':
            print("✅ SQLMap installed successfully!")
            return True
        else:
            print(f"❌ Installation failed: {data.get('message')}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_run_sqlmap():
    """Test SQLMap execution"""
    print_section("🚀 SQLMap Execution Test")
    try:
        test_url = "http://testphp.vulnweb.com/artists.php?artist=1"
        
        data = {
            'target_url': test_url,
            'additional_params': '--threads=1',
            'username': 'test_user'
        }
        
        print(f"Testing with URL: {test_url}")
        response = requests.post(f"{BASE_URL}/run_sqlmap", data=data)
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('status') == 'success':
            task_id = result.get('task_id')
            print(f"✅ Scan started! Task ID: {task_id}")
            
            # Poll for results
            print("\n⏳ Waiting for results...")
            for i in range(10):
                time.sleep(3)
                status_response = requests.get(f"{BASE_URL}/task_status/{task_id}")
                status_data = status_response.json()
                
                print(f"   Progress: {status_data.get('progress')}% - Status: {status_data.get('status')}")
                
                if status_data.get('status') in ['completed', 'failed']:
                    break
            
            print(f"\n📊 Final Status: {status_data.get('status')}")
            print(f"   Databases found: {len(status_data.get('databases', []))}")
            print(f"   DBMS: {status_data.get('dbms')}")
            
            if status_data.get('status') == 'completed':
                print("✅ Scan completed successfully!")
                return True
            else:
                print(f"❌ Scan failed: {status_data.get('error')}")
                return False
        else:
            print(f"❌ Failed to start scan: {result.get('message')}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_methods():
    """Test different SQLMap execution methods"""
    print_section("🧪 Testing Different Methods")
    try:
        test_url = "http://testphp.vulnweb.com/artists.php?artist=1"
        
        data = {'test_url': test_url}
        
        print(f"Starting method tests with URL: {test_url}")
        response = requests.post(f"{BASE_URL}/test_methods", data=data)
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('status') == 'running':
            print("✅ Tests started!")
            
            # Wait for tests to complete
            print("\n⏳ Waiting for test results...")
            for i in range(20):
                time.sleep(5)
                results_response = requests.get(f"{BASE_URL}/test_results")
                results_data = results_response.json()
                
                if results_data.get('status') == 'completed':
                    print("\n📊 Test Results:")
                    print(f"   Total methods: {results_data.get('total_methods')}")
                    print(f"   ✅ Working: {results_data.get('working_methods_count')}")
                    print(f"   ❌ Failed: {results_data.get('failed_methods_count')}")
                    
                    if results_data.get('best_method'):
                        best = results_data['best_method']
                        print(f"\n🎯 Best Method: {best['name']}")
                        print(f"   Execution time: {best['execution_time']:.2f}s")
                    
                    print("\n✅ Working methods:")
                    for method in results_data.get('working_methods', []):
                        print(f"   • {method['name']} ({method['execution_time']:.2f}s)")
                    
                    print("\n❌ Failed methods:")
                    for method in results_data.get('failed_methods', []):
                        print(f"   • {method['name']} - {method.get('error', 'Unknown error')}")
                    
                    return results_data.get('working_methods_count', 0) > 0
                else:
                    print(f"   Still running... ({i+1}/20)")
            
            print("⏰ Timeout waiting for results")
            return False
        else:
            print(f"❌ Failed to start tests: {result.get('message')}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n" + "="*60)
    print("  SQLMap Backend Test Suite")
    print("="*60)
    
    results = []
    
    # Test 1: Health Check
    results.append(("Health Check", test_health()))
    
    if not results[-1][1]:
        print("\n❌ Server is not running. Please start the server first.")
        return
    
    # Test 2: Check SQLMap
    results.append(("SQLMap Check", test_check_sqlmap()))
    
    # Test 3: Install SQLMap if not installed
    if not results[-1][1]:
        print("\n📥 Installing SQLMap...")
        results.append(("SQLMap Install", test_install_sqlmap()))
    
    # Test 4: Test Methods
    print("\n🧪 Testing different execution methods...")
    results.append(("Method Tests", test_methods()))
    
    # Summary
    print_section("📊 Test Summary")
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total_pass = sum(1 for _, success in results if success)
    total_tests = len(results)
    
    print(f"\n{'='*60}")
    print(f"  Total: {total_pass}/{total_tests} tests passed")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
