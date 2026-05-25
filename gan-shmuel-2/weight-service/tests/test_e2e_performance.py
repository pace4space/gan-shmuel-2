"""Performance and load testing for Weight Service  API."""

import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


class TestPerformanceBasics:
    """Test basic performance characteristics."""

    def test_health_check_response_time(self, client):
        """Test that health check responds quickly."""
        start_time = time.time()
        
        response = client.get("/health")
        
        end_time = time.time()
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 1.0  # Should respond within 1 second

    def test_weight_recording_response_time(self, client):
        """Test that weight recording responds within reasonable time."""
        request_data = {
            "direction": "in",
            "truck": "PERF001",
            "containers": "C001,C002",
            "weight": 5000,
            "unit": "kg"
        }
        
        start_time = time.time()
        
        response = client.post("/weight", json=request_data)
        
        end_time = time.time()
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 2.0  # Should respond within 2 seconds

    def test_query_response_time(self, client):
        """Test that queries respond within reasonable time."""
        # Create some test data first
        for i in range(5):
            request_data = {
                "direction": "in",
                "truck": f"QUERY{i:03d}",
                "containers": f"C{i:03d}",
                "weight": 5000 + i * 100,
                "unit": "kg"
            }
            client.post("/weight", json=request_data)
        
        start_time = time.time()
        
        response = client.get("/weight")
        
        end_time = time.time()
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 1.0  # Should respond within 1 second
        assert len(response.json()) >= 5


class TestConcurrentOperations:
    """Test concurrent API operations."""

    def test_concurrent_weight_recordings(self, client):
        """Test multiple concurrent weight recording operations."""
        def create_weight_transaction(truck_suffix: int) -> Dict[str, Any]:
            request_data = {
                "direction": "in",
                "truck": f"CONC{truck_suffix:03d}",
                "containers": f"C{truck_suffix:03d}",
                "weight": 5000 + truck_suffix * 100,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            return {
                "truck": request_data["truck"],
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None
            }
        
        # Create 10 concurrent requests
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(create_weight_transaction, i) for i in range(10)]
            results = [future.result() for future in as_completed(futures)]
        
        # Verify all succeeded
        successful_results = [r for r in results if r["status_code"] == 200]
        assert len(successful_results) == 10
        
        # Verify all have unique session IDs
        session_ids = [r["response"]["id"] for r in successful_results]
        assert len(set(session_ids)) == 10

    def test_concurrent_queries(self, client):
        """Test multiple concurrent query operations."""
        # Create some test data
        for i in range(3):
            request_data = {
                "direction": "in",
                "truck": f"CQUERY{i:03d}",
                "containers": f"C{i:03d}",
                "weight": 6000 + i * 200,
                "unit": "kg"
            }
            client.post("/weight", json=request_data)
        
        def query_weights() -> Dict[str, Any]:
            response = client.get("/weight")
            return {
                "status_code": response.status_code,
                "count": len(response.json()) if response.status_code == 200 else 0
            }
        
        # Execute 20 concurrent queries
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(query_weights) for _ in range(20)]
            results = [future.result() for future in as_completed(futures)]
        
        # Verify all succeeded
        successful_results = [r for r in results if r["status_code"] == 200]
        assert len(successful_results) == 20
        
        # Verify consistent results
        counts = [r["count"] for r in successful_results]
        assert all(count >= 3 for count in counts)  # At least our test data

    def test_mixed_concurrent_operations(self, client):
        """Test mix of concurrent reads and writes."""
        def create_transaction(index: int) -> str:
            request_data = {
                "direction": "in",
                "truck": f"MIX{index:03d}",
                "containers": f"C{index:03d}",
                "weight": 5000,
                "unit": "kg"
            }
            response = client.post("/weight", json=request_data)
            return "write_success" if response.status_code == 200 else "write_failed"
        
        def query_transactions() -> str:
            response = client.get("/weight")
            return "read_success" if response.status_code == 200 else "read_failed"
        
        def check_health() -> str:
            response = client.get("/health")
            return "health_success" if response.status_code == 200 else "health_failed"
        
        # Mix of operations
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = []
            
            # 5 writes
            for i in range(5):
                futures.append(executor.submit(create_transaction, i))
            
            # 10 reads
            for _ in range(10):
                futures.append(executor.submit(query_transactions))
            
            # 5 health checks
            for _ in range(5):
                futures.append(executor.submit(check_health))
            
            results = [future.result() for future in as_completed(futures)]
        
        # Verify results
        assert results.count("write_success") == 5
        assert results.count("read_success") == 10
        assert results.count("health_success") == 5


class TestScalabilityLimits:
    """Test system behavior under load."""

    def test_many_containers_in_single_transaction(self, client):
        """Test transaction with many containers."""
        # Create transaction with 50 containers
        containers = ",".join([f"C{i:03d}" for i in range(50)])
        
        request_data = {
            "direction": "in",
            "truck": "SCALE001",
            "containers": containers,
            "weight": 25000,  # 25 tons
            "unit": "kg"
        }
        
        start_time = time.time()
        response = client.post("/weight", json=request_data)
        end_time = time.time()
        
        assert response.status_code == 200
        assert end_time - start_time < 3.0  # Should complete within 3 seconds
        
        # Verify containers are properly stored
        data = response.json()
        session_id = data["id"]
        
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        our_transaction = next((t for t in transactions if t["id"] == session_id), None)
        assert our_transaction is not None
        assert len(our_transaction["containers"]) == 50

    def test_rapid_sequential_transactions(self, client):
        """Test rapid sequential transaction creation."""
        start_time = time.time()
        session_ids = []
        
        # Create 20 transactions rapidly
        for i in range(20):
            request_data = {
                "direction": "in",
                "truck": f"RAPID{i:03d}",
                "containers": f"C{i:03d}",
                "weight": 5000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            session_ids.append(response.json()["id"])
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Should average less than 0.5 seconds per transaction
        assert total_time < 10.0
        
        # Verify all transactions exist
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        found_sessions = [t["id"] for t in transactions if t["id"] in session_ids]
        assert len(found_sessions) == 20

    def test_large_query_result_handling(self, client):
        """Test handling of large query results."""
        initial_query = client.get("/weight")
        initial_count = len(initial_query.json())
        
        # Create many transactions
        for i in range(30):
            request_data = {
                "direction": "in" if i % 2 == 0 else "none",
                "truck": f"LARGE{i:03d}" if i % 2 == 0 else "na",
                "containers": f"C{i:03d},C{i:03d}1",
                "weight": 4000 + i * 50,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
        
        # Query all transactions
        start_time = time.time()
        response = client.get("/weight")
        end_time = time.time()
        
        assert response.status_code == 200
        assert end_time - start_time < 2.0  # Should respond within 2 seconds
        
        transactions = response.json()
        assert len(transactions) >= initial_count + 30


class TestResourceUsagePatterns:
    """Test patterns that might stress system resources."""

    def test_repeated_same_truck_operations(self, client):
        """Test repeated operations on the same truck."""
        truck_id = "REPEAT001"
        
        # Create multiple IN transactions for same truck using force flag
        for i in range(10):
            request_data = {
                "direction": "in",
                "truck": truck_id,
                "containers": f"C{i:03d}",
                "weight": 5000 + i * 100,
                "unit": "kg",
                "force": True  # Override duplicate protection
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
        
        # Verify truck has multiple sessions
        truck_response = client.get(f"/item/{truck_id}")
        assert truck_response.status_code == 200
        
        truck_data = truck_response.json()
        assert len(truck_data["sessions"]) == 10

    def test_many_unknown_containers_accumulation(self, client):
        """Test accumulation of many unknown containers."""
        # Create transactions with many different unknown containers
        for batch in range(5):
            containers = ",".join([f"UNK{batch}{i:02d}" for i in range(20)])
            
            request_data = {
                "direction": "in",
                "truck": f"UNKBATCH{batch:03d}",
                "containers": containers,
                "weight": 8000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
        
        # Check unknown containers endpoint performance
        start_time = time.time()
        response = client.get("/unknown")
        end_time = time.time()
        
        assert response.status_code == 200
        assert end_time - start_time < 1.0  # Should respond within 1 second
        
        unknowns = response.json()
        assert len(unknowns) >= 100  # Should have all our unknown containers

    def test_complex_filtering_performance(self, client):
        """Test performance of complex query filters."""
        # Create diverse test data
        directions = ["in", "out", "none"]
        for i in range(30):
            direction = directions[i % 3]
            truck = f"FILTER{i:03d}" if direction != "none" else "na"
            
            request_data = {
                "direction": direction,
                "truck": truck,
                "containers": f"C{i:03d}",
                "weight": 4000 + i * 100,
                "unit": "kg"
            }
            
            if direction == "out":
                # For OUT transactions, first create IN
                in_request = {
                    "direction": "in",
                    "truck": truck,
                    "containers": f"C{i:03d}",
                    "weight": 6000 + i * 100,
                    "unit": "kg"
                }
                # This might fail due to unknown containers, but that's OK for this test
                client.post("/weight", json=in_request)
            
            # This might fail for OUT due to business logic, but that's expected
            client.post("/weight", json=request_data)
        
        # Test various filter combinations
        filter_tests = [
            "/weight?filter=in",
            "/weight?filter=none",
            "/weight?filter=in,none",
            "/weight?from=20240101000000&to=20251231235959",
            "/weight?filter=in&from=20240101000000&to=20251231235959",
        ]
        
        for filter_url in filter_tests:
            start_time = time.time()
            response = client.get(filter_url)
            end_time = time.time()
            
            # Should respond successfully and quickly
            assert response.status_code == 200
            assert end_time - start_time < 1.0
            assert isinstance(response.json(), list)


class TestMemoryAndStateManagement:
    """Test memory usage and state management patterns."""

    def test_session_id_uniqueness_at_scale(self, client):
        """Test that session IDs remain unique even with many transactions."""
        session_ids = set()
        
        # Create 100 transactions and collect session IDs
        for i in range(100):
            request_data = {
                "direction": "in",
                "truck": f"UNIQUE{i:03d}",
                "containers": f"C{i:03d}",
                "weight": 5000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            
            session_id = response.json()["id"]
            assert session_id not in session_ids  # Must be unique
            session_ids.add(session_id)
        
        assert len(session_ids) == 100

    def test_consistent_state_across_operations(self, client):
        """Test that system state remains consistent across many operations."""
        operations = []
        
        # Perform mixed operations and track expected state
        for i in range(20):
            # Create IN transaction
            request_data = {
                "direction": "in",
                "truck": f"STATE{i:03d}",
                "containers": f"C{i:03d}",
                "weight": 5000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            
            operations.append({
                "type": "in",
                "truck": request_data["truck"],
                "session_id": response.json()["id"]
            })
            
            # Query state
            query_response = client.get("/weight")
            assert query_response.status_code == 200
            
            # Verify our transaction appears
            transactions = query_response.json()
            assert any(t["id"] == operations[-1]["session_id"] for t in transactions)
        
        # Final consistency check
        final_query = client.get("/weight")
        final_transactions = final_query.json()
        
        # Should have at least our 20 transactions
        our_session_ids = [op["session_id"] for op in operations]
        found_sessions = [t["id"] for t in final_transactions if t["id"] in our_session_ids]
        assert len(found_sessions) == 20

    def test_error_recovery_after_load(self, client):
        """Test that system recovers properly after handling load."""
        # Create load with some failures
        success_count = 0
        error_count = 0
        
        for i in range(50):
            # Mix of valid and invalid requests
            if i % 5 == 0:
                # Invalid request (negative weight)
                request_data = {
                    "direction": "in",
                    "truck": f"RECOVERY{i:03d}",
                    "containers": f"C{i:03d}",
                    "weight": -1000,  # Invalid
                    "unit": "kg"
                }
            else:
                # Valid request
                request_data = {
                    "direction": "in",
                    "truck": f"RECOVERY{i:03d}",
                    "containers": f"C{i:03d}",
                    "weight": 5000,
                    "unit": "kg"
                }
            
            response = client.post("/weight", json=request_data)
            
            if response.status_code == 200:
                success_count += 1
            else:
                error_count += 1
        
        assert success_count == 40  # 80% should succeed
        assert error_count == 10   # 20% should fail
        
        # Verify system still works normally
        test_request = {
            "direction": "in",
            "truck": "POSTLOAD001",
            "containers": "C999",
            "weight": 5000,
            "unit": "kg"
        }
        
        response = client.post("/weight", json=test_request)
        assert response.status_code == 200
        
        # Health check should still work
        health_response = client.get("/health")
        assert health_response.status_code == 200
        assert health_response.json()["status"] == "OK"