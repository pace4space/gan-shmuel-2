"""End-to-end tests for complex business scenarios and edge cases."""

import json
from datetime import datetime, timedelta
from typing import Dict, Any, List

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


class TestComplexWeighingScenarios:
    """Test complex real-world weighing scenarios."""

    def test_same_truck_multiple_loads_same_day(self, client):
        """Test same truck making multiple trips in one day."""
        truck_id = "MULTI001"
        session_ids = []
        
        # Truck makes 3 trips during the day
        for trip in range(3):
            # IN transaction
            in_request = {
                "direction": "in",
                "truck": truck_id,
                "containers": f"C{trip:02d}1,C{trip:02d}2",
                "weight": 8000 + trip * 500,
                "unit": "kg",
                "produce": ["apples", "oranges", "bananas"][trip],
                "force": trip > 0  # Force flag for subsequent trips
            }
            
            in_response = client.post("/weight", json=in_request)
            assert in_response.status_code == 200
            session_ids.append(in_response.json()["id"])
        
        # Verify truck has multiple sessions
        truck_response = client.get(f"/item/{truck_id}")
        assert truck_response.status_code == 200
        
        truck_data = truck_response.json()
        assert len(truck_data["sessions"]) == 3
        
        # Verify all sessions are tracked
        for session_id in session_ids:
            assert session_id in truck_data["sessions"]

    def test_truck_returns_without_completing_previous_session(self, client):
        """Test truck starting new session before completing previous one."""
        truck_id = "INCOMPLETE001"
        
        # First IN transaction
        first_in = {
            "direction": "in",
            "truck": truck_id,
            "containers": "C001,C002",
            "weight": 9000,
            "unit": "kg",
            "produce": "apples"
        }
        
        first_response = client.post("/weight", json=first_in)
        assert first_response.status_code == 200
        first_session = first_response.json()["id"]
        
        # Second IN transaction without completing first (should fail without force)
        second_in = {
            "direction": "in",
            "truck": truck_id,
            "containers": "C003,C004",
            "weight": 8500,
            "unit": "kg",
            "produce": "oranges"
        }
        
        second_response = client.post("/weight", json=second_in)
        assert second_response.status_code == 400  # Should fail due to incomplete session
        
        # With force flag, should succeed
        second_in["force"] = True
        forced_response = client.post("/weight", json=second_in)
        assert forced_response.status_code == 200
        second_session = forced_response.json()["id"]
        
        # Verify both sessions exist
        truck_response = client.get(f"/item/{truck_id}")
        truck_data = truck_response.json()
        assert first_session in truck_data["sessions"]
        assert second_session in truck_data["sessions"]

    def test_container_reuse_across_different_trucks(self, client):
        """Test same containers used by different trucks."""
        containers = "REUSE001,REUSE002"
        trucks = ["TRUCK_A", "TRUCK_B", "TRUCK_C"]
        
        # Multiple trucks use same containers
        for truck in trucks:
            request_data = {
                "direction": "in",
                "truck": truck,
                "containers": containers,
                "weight": 7000,
                "unit": "kg",
                "produce": "mixed"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
        
        # Verify unknown containers list includes reused containers
        unknown_response = client.get("/unknown")
        unknowns = unknown_response.json()
        assert "REUSE001" in unknowns
        assert "REUSE002" in unknowns
        
        # Verify each truck has its session
        for truck in trucks:
            truck_response = client.get(f"/item/{truck}")
            assert truck_response.status_code == 200
            truck_data = truck_response.json()
            assert len(truck_data["sessions"]) >= 1

    def test_large_container_shipment(self, client):
        """Test handling very large container shipments."""
        # Truck with 20 containers
        containers = ",".join([f"LARGE{i:03d}" for i in range(20)])
        
        request_data = {
            "direction": "in",
            "truck": "BIGLOAD001",
            "containers": containers,
            "weight": 45000,  # 45 tons
            "unit": "kg",
            "produce": "bulk_grain"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["bruto"] == 45000
        
        # Verify transaction appears in queries
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        our_transaction = next((t for t in transactions if t["id"] == data["id"]), None)
        assert our_transaction is not None
        assert len(our_transaction["containers"]) == 20
        assert our_transaction["bruto"] == 45000

    def test_mixed_container_types_and_sizes(self, client):
        """Test transactions with mixed container types."""
        mixed_containers = "SMALL001,MEDIUM002,LARGE003,XL004,CUSTOM005"
        
        request_data = {
            "direction": "in",
            "truck": "MIXED001",
            "containers": mixed_containers,
            "weight": 15000,
            "unit": "kg",
            "produce": "mixed_produce"
        }
        
        response = client.post("/weight", json=request_data)
        assert response.status_code == 200
        
        # Check that all containers are tracked as unknown
        unknown_response = client.get("/unknown")
        unknowns = unknown_response.json()
        
        for container in ["SMALL001", "MEDIUM002", "LARGE003", "XL004", "CUSTOM005"]:
            assert container in unknowns


class TestBusinessRuleEnforcement:
    """Test enforcement of business rules and constraints."""

    def test_weight_consistency_checks(self, client):
        """Test weight consistency across related transactions."""
        truck_id = "CONSISTENCY001"
        containers = "CONSIST001,CONSIST002"
        
        # IN transaction with specific weight
        in_request = {
            "direction": "in",
            "truck": truck_id,
            "containers": containers,
            "weight": 10000,
            "unit": "kg",
            "produce": "apples"
        }
        
        in_response = client.post("/weight", json=in_request)
        assert in_response.status_code == 200
        
        # OUT transaction with impossible weight (higher than IN)
        out_request = {
            "direction": "out",
            "truck": truck_id,
            "containers": containers,
            "weight": 12000,  # Higher than IN weight
            "unit": "kg"
        }
        
        out_response = client.post("/weight", json=out_request)
        # Should fail due to unknown containers, but would also be logically inconsistent
        assert out_response.status_code == 400

    def test_produce_type_consistency(self, client):
        """Test produce type handling across transactions."""
        truck_id = "PRODUCE001"
        
        # IN with specific produce
        in_request = {
            "direction": "in",
            "truck": truck_id,
            "containers": "PROD001",
            "weight": 6000,
            "unit": "kg",
            "produce": "organic_apples"
        }
        
        in_response = client.post("/weight", json=in_request)
        assert in_response.status_code == 200
        
        # Verify produce is recorded
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        our_transaction = next((t for t in transactions if t["id"] == in_response.json()["id"]), None)
        assert our_transaction is not None
        assert our_transaction["produce"] == "organic_apples"

    def test_truck_capacity_edge_cases(self, client):
        """Test extreme truck capacity scenarios."""
        extreme_weights = [
            {"weight": 1, "description": "minimal_load"},
            {"weight": 80000, "description": "maximum_legal_weight"},
            {"weight": 150000, "description": "overweight_scenario"}
        ]
        
        for i, scenario in enumerate(extreme_weights):
            request_data = {
                "direction": "in",
                "truck": f"EXTREME{i:03d}",
                "containers": f"C{i:03d}",
                "weight": scenario["weight"],
                "unit": "kg",
                "produce": scenario["description"]
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200  # System should accept extreme but valid weights
            
            data = response.json()
            assert data["bruto"] == scenario["weight"]

    def test_unit_conversion_precision(self, client):
        """Test precision of unit conversions."""
        # Test precise weight conversions
        test_cases = [
            {"lbs": 2204, "expected_kg_approx": 1000},
            {"lbs": 1102, "expected_kg_approx": 500},
            {"lbs": 4409, "expected_kg_approx": 2000}
        ]
        
        for i, case in enumerate(test_cases):
            request_data = {
                "direction": "in",
                "truck": f"CONVERT{i:03d}",
                "containers": f"CONV{i:03d}",
                "weight": case["lbs"],
                "unit": "lbs"
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            
            data = response.json()
            converted_weight = data["bruto"]
            
            # Should be approximately the expected kg value (within 5% tolerance)
            expected = case["expected_kg_approx"]
            tolerance = expected * 0.05
            assert abs(converted_weight - expected) <= tolerance


class TestTimeBasedScenarios:
    """Test time-based business scenarios."""

    def test_query_filtering_by_date_ranges(self, client):
        """Test querying transactions by specific date ranges."""
        # Create transactions with different produces to distinguish them
        produces = ["morning_apples", "afternoon_oranges", "evening_bananas"]
        session_ids = []
        
        for i, produce in enumerate(produces):
            request_data = {
                "direction": "in",
                "truck": f"TIME{i:03d}",
                "containers": f"T{i:03d}",
                "weight": 5000 + i * 500,
                "unit": "kg",
                "produce": produce
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            session_ids.append(response.json()["id"])
        
        # Test date range queries
        current_date = datetime.now()
        
        # Today's date range
        from_date = current_date.strftime("%Y%m%d000000")
        to_date = current_date.strftime("%Y%m%d235959")
        
        date_query = client.get(f"/weight?from={from_date}&to={to_date}")
        assert date_query.status_code == 200
        
        transactions = date_query.json()
        # Should include our recent transactions
        our_transactions = [t for t in transactions if t["id"] in session_ids]
        assert len(our_transactions) == 3

    def test_session_timeout_simulation(self, client):
        """Test behavior with very old incomplete sessions."""
        truck_id = "TIMEOUT001"
        
        # Create IN transaction
        in_request = {
            "direction": "in",
            "truck": truck_id,
            "containers": "TIMEOUT_C001",
            "weight": 7000,
            "unit": "kg",
            "produce": "test_produce"
        }
        
        in_response = client.post("/weight", json=in_request)
        assert in_response.status_code == 200
        session_id = in_response.json()["id"]
        
        # Simulate new transaction after "timeout" (using force)
        new_request = {
            "direction": "in",
            "truck": truck_id,
            "containers": "TIMEOUT_C002",
            "weight": 6500,
            "unit": "kg",
            "produce": "new_produce",
            "force": True
        }
        
        new_response = client.post("/weight", json=new_request)
        assert new_response.status_code == 200
        new_session_id = new_response.json()["id"]
        
        # Verify both sessions exist
        truck_response = client.get(f"/item/{truck_id}")
        truck_data = truck_response.json()
        assert session_id in truck_data["sessions"]
        assert new_session_id in truck_data["sessions"]


class TestErrorRecoveryScenarios:
    """Test error recovery and system resilience."""

    def test_recovery_after_invalid_transaction_attempts(self, client):
        """Test system recovery after multiple invalid attempts."""
        truck_id = "RECOVERY001"
        
        # Multiple invalid attempts
        invalid_attempts = [
            {"direction": "out", "truck": truck_id, "containers": "C001", "weight": 5000},  # OUT without IN
            {"direction": "in", "truck": "", "containers": "C002", "weight": 5000},  # Empty truck
            {"direction": "in", "truck": truck_id, "containers": "", "weight": 5000},  # Empty containers
            {"direction": "in", "truck": truck_id, "containers": "C003", "weight": -100},  # Negative weight
        ]
        
        for attempt in invalid_attempts:
            response = client.post("/weight", json=attempt)
            assert response.status_code in [400, 422]
        
        # Valid transaction should work after invalid attempts
        valid_request = {
            "direction": "in",
            "truck": truck_id,
            "containers": "RECOVERY_C001",
            "weight": 6000,
            "unit": "kg",
            "produce": "recovery_test"
        }
        
        valid_response = client.post("/weight", json=valid_request)
        assert valid_response.status_code == 200
        
        # System should be fully functional
        health_response = client.get("/health")
        assert health_response.status_code == 200
        assert health_response.json()["status"] == "OK"

    def test_partial_failure_handling(self, client):
        """Test handling of partial failures in complex operations."""
        # Test with containers that have complex names that might cause issues
        problematic_containers = [
            "NORMAL001",  # Should work
            "SPECIAL-002",  # Might work
            "VERY_LONG_CONTAINER_NAME_THAT_MIGHT_EXCEED_LIMITS_003",  # Might fail
            "UNICODE_测试_004",  # Might fail
        ]
        
        for i, container in enumerate(problematic_containers):
            request_data = {
                "direction": "in",
                "truck": f"PARTIAL{i:03d}",
                "containers": container,
                "weight": 5000,
                "unit": "kg"
            }
            
            response = client.post("/weight", json=request_data)
            # Some might succeed, some might fail - system should handle both gracefully
            assert response.status_code in [200, 400, 422]
            
            if response.status_code != 200:
                # If it failed, error should be descriptive
                assert "detail" in response.json()
        
        # System should still be healthy
        health_response = client.get("/health")
        assert health_response.status_code == 200

    def test_database_consistency_after_errors(self, client):
        """Test that database remains consistent after various errors."""
        initial_query = client.get("/weight")
        initial_count = len(initial_query.json())
        
        # Try various operations that might cause issues
        problematic_operations = [
            # Very large data
            {
                "direction": "in",
                "truck": "CONSISTENCY001",
                "containers": ",".join([f"HUGE{i:04d}" for i in range(100)]),
                "weight": 100000,
                "unit": "kg"
            },
            # Invalid but well-formed data
            {
                "direction": "invalid_direction",
                "truck": "CONSISTENCY002",
                "containers": "C001",
                "weight": 5000,
                "unit": "kg"
            },
            # Boundary conditions
            {
                "direction": "in",
                "truck": "A" * 50,  # Very long truck ID
                "containers": "C001",
                "weight": 1,
                "unit": "kg"
            }
        ]
        
        success_count = 0
        error_count = 0
        
        for operation in problematic_operations:
            response = client.post("/weight", json=operation)
            if response.status_code == 200:
                success_count += 1
            else:
                error_count += 1
        
        # Verify database consistency
        final_query = client.get("/weight")
        final_count = len(final_query.json())
        
        # Final count should be initial count + successful operations
        assert final_count == initial_count + success_count
        
        # System should still be responsive
        test_request = {
            "direction": "in",
            "truck": "POSTTEST001",
            "containers": "POSTTEST_C001",
            "weight": 5000,
            "unit": "kg"
        }
        
        test_response = client.post("/weight", json=test_request)
        assert test_response.status_code == 200


class TestRealWorldOperationalScenarios:
    """Test scenarios that mirror real-world operations."""

    def test_busy_morning_rush_simulation(self, client):
        """Simulate busy morning with multiple trucks arriving."""
        morning_trucks = []
        
        # 10 trucks arrive in quick succession
        for i in range(10):
            truck_data = {
                "truck_id": f"MORNING{i:03d}",
                "containers": f"M{i:03d}1,M{i:03d}2,M{i:03d}3",
                "weight": 8000 + i * 200,
                "produce": ["apples", "oranges", "bananas", "grapes", "pears"][i % 5]
            }
            
            request_data = {
                "direction": "in",
                "truck": truck_data["truck_id"],
                "containers": truck_data["containers"],
                "weight": truck_data["weight"],
                "unit": "kg",
                "produce": truck_data["produce"]
            }
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            
            truck_data["session_id"] = response.json()["id"]
            morning_trucks.append(truck_data)
        
        # Verify all trucks were processed
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        morning_session_ids = [truck["session_id"] for truck in morning_trucks]
        found_sessions = [t["id"] for t in transactions if t["id"] in morning_session_ids]
        assert len(found_sessions) == 10
        
        # Check unknown containers accumulated
        unknown_response = client.get("/unknown")
        unknowns = unknown_response.json()
        
        # Should have containers from all morning trucks
        expected_containers = []
        for truck in morning_trucks:
            expected_containers.extend(truck["containers"].split(","))
        
        for container in expected_containers:
            assert container in unknowns

    def test_mixed_operations_throughout_day(self, client):
        """Simulate mixed operations throughout a day."""
        operations = []
        
        # Mix of IN, OUT, and NONE operations
        operation_types = [
            {"direction": "in", "truck": "DAY001", "containers": "D001,D002"},
            {"direction": "none", "containers": "D003,D004"},
            {"direction": "in", "truck": "DAY002", "containers": "D005,D006", "force": False},
            {"direction": "none", "containers": "D007"},
            {"direction": "in", "truck": "DAY003", "containers": "D008,D009,D010"},
        ]
        
        for i, op in enumerate(operation_types):
            request_data = {
                "direction": op["direction"],
                "containers": op["containers"],
                "weight": 5000 + i * 300,
                "unit": "kg"
            }
            
            if "truck" in op:
                request_data["truck"] = op["truck"]
            if "force" in op:
                request_data["force"] = op["force"]
            if op["direction"] in ["in", "out"]:
                request_data["produce"] = f"produce_{i}"
            
            response = client.post("/weight", json=request_data)
            assert response.status_code == 200
            
            operations.append({
                "request": request_data,
                "response": response.json(),
                "session_id": response.json()["id"]
            })
        
        # Verify all operations are tracked
        query_response = client.get("/weight")
        transactions = query_response.json()
        
        for operation in operations:
            session_id = operation["session_id"]
            transaction = next((t for t in transactions if t["id"] == session_id), None)
            assert transaction is not None
            assert transaction["direction"] == operation["request"]["direction"]

    def test_end_of_day_reporting_scenario(self, client):
        """Test end-of-day reporting functionality."""
        # Create various transactions throughout the "day"
        daily_transactions = []
        
        # Different types of loads
        load_types = [
            {"produce": "apples", "avg_weight": 7000, "truck_count": 3},
            {"produce": "oranges", "avg_weight": 6500, "truck_count": 2},
            {"produce": "bananas", "avg_weight": 8000, "truck_count": 4},
        ]
        
        truck_counter = 1
        for load_type in load_types:
            for i in range(load_type["truck_count"]):
                request_data = {
                    "direction": "in",
                    "truck": f"EOD{truck_counter:03d}",
                    "containers": f"EOD_C{truck_counter:03d}1,EOD_C{truck_counter:03d}2",
                    "weight": load_type["avg_weight"] + (i * 100),
                    "unit": "kg",
                    "produce": load_type["produce"]
                }
                
                response = client.post("/weight", json=request_data)
                assert response.status_code == 200
                
                daily_transactions.append({
                    "session_id": response.json()["id"],
                    "produce": load_type["produce"],
                    "weight": request_data["weight"],
                    "truck": request_data["truck"]
                })
                
                truck_counter += 1
        
        # Generate end-of-day report by querying all transactions
        query_response = client.get("/weight")
        all_transactions = query_response.json()
        
        # Filter to today's transactions
        todays_session_ids = [dt["session_id"] for dt in daily_transactions]
        todays_transactions = [t for t in all_transactions if t["id"] in todays_session_ids]
        
        assert len(todays_transactions) == 9  # 3+2+4 trucks
        
        # Verify produce type distribution
        produce_counts = {}
        for transaction in todays_transactions:
            produce = transaction.get("produce", "unknown")
            produce_counts[produce] = produce_counts.get(produce, 0) + 1
        
        assert produce_counts.get("apples", 0) == 3
        assert produce_counts.get("oranges", 0) == 2
        assert produce_counts.get("bananas", 0) == 4
        
        # Check unknown containers for the day
        unknown_response = client.get("/unknown")
        unknowns = unknown_response.json()
        
        # Should include all containers from today's transactions
        expected_containers = []
        for dt in daily_transactions:
            expected_containers.extend([f"EOD_C{dt['truck'][-3:]}1", f"EOD_C{dt['truck'][-3:]}2"])
        
        for container in expected_containers:
            assert container in unknowns