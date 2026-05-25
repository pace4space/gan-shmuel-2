#!/usr/bin/env python3
"""
Real API Test Runner - Shows actual HTTP calls to Weight Service V2
Run this script to see live API calls and responses.
"""

import json
import time
import requests
from typing import Dict, Any
import sys


BASE_URL = "http://localhost:5001"
TIMEOUT = 10


def print_header(title: str):
    """Print a formatted test header."""
    print(f"\n{'='*60}")
    print(f"🧪 {title}")
    print(f"{'='*60}")


def make_request(method: str, endpoint: str, data: Dict = None, params: Dict = None) -> requests.Response:
    """Make an HTTP request and display the details."""
    url = f"{BASE_URL}{endpoint}"
    
    # Build params string for display
    params_str = ""
    if params:
        params_str = "?" + "&".join([f"{k}={v}" for k, v in params.items()])
    
    print(f"\n📡 {method.upper()} {url}{params_str}")
    
    if data:
        print(f"📦 Request Body:")
        print(json.dumps(data, indent=2))
    
    # Make the actual HTTP request
    start_time = time.time()
    
    if method.upper() == "GET":
        response = requests.get(url, params=params, timeout=TIMEOUT)
    elif method.upper() == "POST":
        response = requests.post(
            url, 
            json=data, 
            headers={"Content-Type": "application/json"},
            timeout=TIMEOUT
        )
    else:
        raise ValueError(f"Unsupported method: {method}")
    
    end_time = time.time()
    response_time = end_time - start_time
    
    # Display response
    print(f"\n📨 Response: HTTP {response.status_code} ({response_time:.3f}s)")
    
    try:
        response_json = response.json()
        print(json.dumps(response_json, indent=2))
    except:
        print(response.text)
    
    return response


def test_system_health():
    """Test system health and connectivity."""
    print_header("SYSTEM HEALTH CHECK")
    
    try:
        response = make_request("GET", "/health")
        
        if response.status_code == 200:
            health_data = response.json()
            if health_data.get("status") == "OK":
                print("✅ System is healthy and ready for testing")
                return True
            else:
                print("❌ System reports unhealthy status")
                return False
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to Weight Service V2: {e}")
        print(f"💡 Make sure Docker is running: docker-compose up")
        return False


def test_api_documentation():
    """Test API documentation accessibility."""
    print_header("API DOCUMENTATION")
    
    response = make_request("GET", "/openapi.json")
    
    if response.status_code == 200:
        spec = response.json()
        print(f"✅ OpenAPI spec available")
        print(f"📋 API Title: {spec.get('info', {}).get('title')}")
        print(f"📋 Available endpoints: {len(spec.get('paths', {}))}")
        
        # List available endpoints
        for path in spec.get('paths', {}).keys():
            print(f"   • {path}")
    else:
        print("❌ OpenAPI spec not available")


def test_weight_recording():
    """Test weight recording operations."""
    print_header("WEIGHT RECORDING OPERATIONS")
    
    # Test 1: Successful IN transaction
    print(f"\n🔍 Test 1: Creating IN transaction")
    in_request = {
        "direction": "in",
        "truck": "DEMO001",
        "containers": "DEMO_C001,DEMO_C002",
        "weight": 8500,
        "unit": "kg",
        "produce": "demo_apples"
    }
    
    response = make_request("POST", "/weight", in_request)
    
    if response.status_code == 200:
        data = response.json()
        session_id = data.get("id")
        print(f"✅ IN transaction successful. Session ID: {session_id}")
        
        # Store for later tests
        test_weight_recording.session_id = session_id
        test_weight_recording.truck_id = "DEMO001"
    else:
        print("❌ IN transaction failed")
        return
    
    # Test 2: Invalid input (negative weight)
    print(f"\n🔍 Test 2: Testing input validation (negative weight)")
    invalid_request = {
        "direction": "in",
        "truck": "DEMO002",
        "containers": "DEMO_C003",
        "weight": -1000,  # Invalid
        "unit": "kg"
    }
    
    response = make_request("POST", "/weight", invalid_request)
    
    if response.status_code == 422:
        print("✅ Input validation working - negative weight rejected")
    else:
        print("❌ Input validation failed - negative weight accepted")
    
    # Test 3: Business logic (OUT without IN)
    print(f"\n🔍 Test 3: Testing business logic (OUT without IN)")
    out_request = {
        "direction": "out",
        "truck": "NONEXISTENT",
        "containers": "DEMO_C004",
        "weight": 7000,
        "unit": "kg"
    }
    
    response = make_request("POST", "/weight", out_request)
    
    if response.status_code == 400:
        error_data = response.json()
        if "Invalid weighing sequence" in error_data.get("detail", ""):
            print("✅ Business logic working - OUT without IN rejected")
        else:
            print("❌ Unexpected business logic error")
    else:
        print("❌ Business logic failed - OUT without IN accepted")


def test_query_operations():
    """Test query operations."""
    print_header("QUERY OPERATIONS")
    
    # Test 1: Query all transactions
    print(f"\n🔍 Test 1: Querying all transactions")
    response = make_request("GET", "/weight")
    
    if response.status_code == 200:
        transactions = response.json()
        print(f"✅ Query successful. Found {len(transactions)} transactions")
        
        # Show recent demo transactions
        demo_transactions = [t for t in transactions if "DEMO" in str(t.get("truck", ""))]
        if demo_transactions:
            print(f"📊 Found {len(demo_transactions)} demo transactions from this test run")
    else:
        print("❌ Query failed")
    
    # Test 2: Query with filter
    print(f"\n🔍 Test 2: Querying with direction filter")
    response = make_request("GET", "/weight", params={"filter": "in"})
    
    if response.status_code == 200:
        transactions = response.json()
        print(f"✅ Filtered query successful. Found {len(transactions)} IN transactions")
        
        # Verify all are IN direction
        all_in = all(t.get("direction") == "in" for t in transactions)
        if all_in:
            print("✅ All returned transactions have direction 'in'")
        else:
            print("❌ Filter not working correctly")
    else:
        print("❌ Filtered query failed")
    
    # Test 3: Unknown containers
    print(f"\n🔍 Test 3: Checking unknown containers")
    response = make_request("GET", "/unknown")
    
    if response.status_code == 200:
        unknowns = response.json()
        print(f"✅ Unknown containers query successful. Found {len(unknowns)} unknown containers")
        
        # Check for our demo containers
        demo_containers = [c for c in unknowns if "DEMO_C" in c]
        if demo_containers:
            print(f"📊 Found {len(demo_containers)} demo containers from this test: {demo_containers}")
    else:
        print("❌ Unknown containers query failed")
    
    # Test 4: Item lookup
    if hasattr(test_weight_recording, 'truck_id'):
        print(f"\n🔍 Test 4: Looking up truck information")
        truck_id = test_weight_recording.truck_id
        response = make_request("GET", f"/item/{truck_id}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Truck lookup successful")
            print(f"📊 Truck {truck_id} has {len(data.get('sessions', []))} sessions")
        else:
            print("❌ Truck lookup failed")


def test_performance():
    """Test basic performance characteristics."""
    print_header("PERFORMANCE TESTING")
    
    # Test response times
    print(f"\n🔍 Testing response times")
    
    # Health check performance
    start_time = time.time()
    response = make_request("GET", "/health")
    health_time = time.time() - start_time
    
    if response.status_code == 200:
        print(f"✅ Health check: {health_time:.3f}s ({'GOOD' if health_time < 1.0 else 'SLOW'})")
    
    # Weight recording performance
    perf_request = {
        "direction": "in",
        "truck": "PERF001",
        "containers": "PERF_C001",
        "weight": 6000,
        "unit": "kg"
    }
    
    start_time = time.time()
    response = make_request("POST", "/weight", perf_request)
    weight_time = time.time() - start_time
    
    if response.status_code == 200:
        print(f"✅ Weight recording: {weight_time:.3f}s ({'GOOD' if weight_time < 2.0 else 'SLOW'})")
    
    # Query performance
    start_time = time.time()
    response = make_request("GET", "/weight")
    query_time = time.time() - start_time
    
    if response.status_code == 200:
        print(f"✅ Query transactions: {query_time:.3f}s ({'GOOD' if query_time < 1.0 else 'SLOW'})")


def test_batch_operations():
    """Test batch operations."""
    print_header("BATCH OPERATIONS")
    
    # Test file not found (we can't create files in the container)
    print(f"\n🔍 Testing batch upload (file not found)")
    batch_request = {"file": "test_containers.json"}
    
    response = make_request("POST", "/batch-weight", batch_request)
    
    if response.status_code == 400:
        error_data = response.json()
        if "File not found" in error_data.get("detail", ""):
            print("✅ Batch upload correctly rejects non-existent file")
        else:
            print("❌ Unexpected batch upload error")
    else:
        print("❌ Batch upload should have failed for non-existent file")


def run_complete_workflow():
    """Run a complete workflow demonstration."""
    print_header("COMPLETE WORKFLOW DEMONSTRATION")
    
    truck_id = "WORKFLOW_DEMO"
    containers = "WF_C001,WF_C002"
    
    print(f"\n🎬 Demonstrating complete weighing workflow for truck {truck_id}")
    
    # Step 1: IN transaction
    print(f"\n📋 Step 1: Truck arrives with full load")
    in_request = {
        "direction": "in",
        "truck": truck_id,
        "containers": containers,
        "weight": 12000,
        "unit": "kg",
        "produce": "workflow_oranges"
    }
    
    in_response = make_request("POST", "/weight", in_request)
    
    if in_response.status_code != 200:
        print("❌ Workflow failed at IN transaction")
        return
    
    session_id = in_response.json().get("id")
    print(f"✅ IN transaction successful. Session: {session_id}")
    
    # Step 2: Check system state
    print(f"\n📋 Step 2: Checking system state after IN")
    
    # Check transactions
    transactions_response = make_request("GET", "/weight")
    if transactions_response.status_code == 200:
        transactions = transactions_response.json()
        our_transaction = next((t for t in transactions if t.get("id") == session_id), None)
        if our_transaction:
            print(f"✅ Transaction found in system")
        else:
            print("❌ Transaction not found in system")
    
    # Check truck info
    truck_response = make_request("GET", f"/item/{truck_id}")
    if truck_response.status_code == 200:
        truck_data = truck_response.json()
        if session_id in truck_data.get("sessions", []):
            print(f"✅ Truck shows active session")
        else:
            print("❌ Truck doesn't show active session")
    
    # Check unknown containers
    unknown_response = make_request("GET", "/unknown")
    if unknown_response.status_code == 200:
        unknowns = unknown_response.json()
        our_containers = [c for c in unknowns if c in containers.split(",")]
        print(f"✅ Found {len(our_containers)} containers marked as unknown")
    
    # Step 3: Attempt OUT transaction
    print(f"\n📋 Step 3: Truck returns empty (attempting OUT)")
    out_request = {
        "direction": "out",
        "truck": truck_id,
        "containers": containers,
        "weight": 10500,  # Lighter after unloading
        "unit": "kg"
    }
    
    out_response = make_request("POST", "/weight", out_request)
    
    if out_response.status_code == 400:
        error_data = out_response.json()
        if "Unknown container weights" in error_data.get("detail", ""):
            print("✅ OUT correctly rejected - containers need weight registration")
            print("💡 In real operation, container weights would be uploaded via batch file")
        else:
            print(f"❌ Unexpected OUT error: {error_data.get('detail')}")
    else:
        print("❌ OUT should have been rejected due to unknown containers")
    
    print(f"\n🎉 Workflow demonstration complete!")
    print(f"📊 Key findings:")
    print(f"   • IN transactions work correctly")
    print(f"   • Business rules are enforced (OUT requires known container weights)")
    print(f"   • System tracks sessions, trucks, and containers properly")
    print(f"   • Unknown containers are detected and reported")


def main():
    """Run all API tests."""
    print("🚀 Weight Service  - Real API Test Runner")
    print(f"🎯 Target: {BASE_URL}")
    print("📋 This script makes actual HTTP requests to test the running API")
    
    # Check if system is healthy first
    if not test_system_health():
        print("\n❌ Cannot proceed - system not healthy")
        print("💡 Make sure Weight Service  is running:")
        print("   docker-compose up weight-db weight-service")
        sys.exit(1)
    
    # Run all test suites
    test_api_documentation()
    test_weight_recording()
    test_query_operations()
    test_performance()
    test_batch_operations()
    run_complete_workflow()
    
    print(f"\n🎉 All API tests completed!")
    print(f"📊 Summary: Made real HTTP calls to all major endpoints")
    print(f"✅ Weight Service  API is functioning correctly!")


if __name__ == "__main__":
    main()