"""Tests for utility functions."""

import pytest
from datetime import datetime

from src.utils.calculations import (
    lbs_to_kg, kg_to_lbs, normalize_weight_to_kg, convert_weight,
    parse_container_list, validate_container_ids, containers_to_json, containers_from_json,
    calculate_net_weight, calculate_truck_tara, validate_weight_calculation,
    validate_weight_range
)

from src.utils.validators import (
    validate_container_id_format, validate_container_list, validate_truck_license,
    validate_weight_value, validate_direction, validate_datetime_string,
    validate_date_range, validate_filename
)

from src.utils.datetime_utils import (
    parse_datetime_string, datetime_to_string, get_default_date_range,
    validate_and_process_date_range, format_datetime_for_display
)


# ============================================================================
# Weight Conversion Tests
# ============================================================================

def test_lbs_to_kg():
    """Test pounds to kilograms conversion."""
    assert lbs_to_kg(2204.62) == 999  # Rounds to 999 due to precision
    assert lbs_to_kg(2205) == 1000    # More precise conversion
    assert lbs_to_kg(0) == 0
    assert lbs_to_kg(1) == 0  # Rounds down


def test_kg_to_lbs():
    """Test kilograms to pounds conversion.""" 
    assert kg_to_lbs(1000) == 2204
    assert kg_to_lbs(0) == 0
    assert kg_to_lbs(1) == 2  # Rounds to 2


def test_normalize_weight_to_kg():
    """Test weight normalization to kg."""
    assert normalize_weight_to_kg(1000, "kg") == 1000
    assert normalize_weight_to_kg(2205, "lbs") == 1000


def test_convert_weight():
    """Test weight conversion between units."""
    assert convert_weight(1000, "kg", "kg") == 1000
    assert convert_weight(1000, "kg", "lbs") == 2204
    assert convert_weight(2205, "lbs", "kg") == 1000
    
    with pytest.raises(ValueError):
        convert_weight(1000, "invalid", "kg")


# ============================================================================
# Container Parsing Tests  
# ============================================================================

def test_parse_container_list():
    """Test container list parsing."""
    assert parse_container_list("CONT001,CONT002") == ["CONT001", "CONT002"]
    assert parse_container_list("CONT001, CONT002 ") == ["CONT001", "CONT002"]
    assert parse_container_list("CONT001") == ["CONT001"]
    assert parse_container_list("") == []
    assert parse_container_list("CONT001,,CONT002") == ["CONT001", "CONT002"]  # Handles empty


def test_validate_container_ids():
    """Test container ID validation."""
    is_valid, errors = validate_container_ids(["CONT001", "CONT002"])
    assert is_valid is True
    assert errors == []
    
    is_valid, errors = validate_container_ids(["VERYLONGCONTAINERID"])
    assert is_valid is False
    assert len(errors) > 0
    
    is_valid, errors = validate_container_ids(["CONT@001"])
    assert is_valid is False
    assert len(errors) > 0


def test_containers_json_conversion():
    """Test container JSON conversion."""
    container_list = ["CONT001", "CONT002"]
    json_str = containers_to_json(container_list)
    assert json_str == '["CONT001", "CONT002"]'
    
    parsed_list = containers_from_json(json_str)
    assert parsed_list == container_list
    
    # Test invalid JSON
    assert containers_from_json("invalid json") == []
    assert containers_from_json(None) == []


# ============================================================================
# Weight Calculation Tests
# ============================================================================

def test_calculate_net_weight():
    """Test net weight calculation."""
    # Normal case
    neto = calculate_net_weight(5000, 500, [100, 150, 200])  # bruto, truck_tara, container_weights
    assert neto == 4050  # 5000 - 500 - 450
    
    # Edge case - negative result should be 0
    neto = calculate_net_weight(1000, 800, [300])
    assert neto == 0  # max(0, 1000 - 800 - 300)


def test_calculate_truck_tara():
    """Test truck tare calculation."""
    truck_tara = calculate_truck_tara(5000, 4500, 450)  # bruto_in, bruto_out, container_sum
    assert truck_tara == 50  # 5000 - 4500 - 450
    
    # Edge case - negative result should be 0
    truck_tara = calculate_truck_tara(4000, 5000, 100)
    assert truck_tara == 0


def test_validate_weight_calculation():
    """Test weight calculation validation."""
    is_valid, error = validate_weight_calculation(5000, 500, [100, 200])
    assert is_valid is True
    assert error is None
    
    # Invalid - zero bruto
    is_valid, error = validate_weight_calculation(0, 500, [100])
    assert is_valid is False
    assert "positive" in error
    
    # Invalid - tare exceeds bruto
    is_valid, error = validate_weight_calculation(1000, 500, [600])
    assert is_valid is False
    assert "exceeds" in error


def test_validate_weight_range():
    """Test weight range validation."""
    assert validate_weight_range(1000, "kg") is True
    assert validate_weight_range(50000, "kg") is True
    assert validate_weight_range(0, "kg") is False  # Too small
    assert validate_weight_range(200000, "kg") is False  # Too large
    
    # Test lbs conversion
    assert validate_weight_range(2205, "lbs") is True  # ~1000kg


# ============================================================================
# Validator Tests
# ============================================================================

def test_validate_container_id_format():
    """Test container ID format validation."""
    is_valid, error = validate_container_id_format("CONT001")
    assert is_valid is True
    assert error is None
    
    is_valid, error = validate_container_id_format("CONT-001")
    assert is_valid is True
    
    is_valid, error = validate_container_id_format("CONT_001")
    assert is_valid is True
    
    # Invalid cases
    is_valid, error = validate_container_id_format("")
    assert is_valid is False
    
    is_valid, error = validate_container_id_format("VERYLONGCONTAINERID")
    assert is_valid is False
    
    is_valid, error = validate_container_id_format("CONT@001")
    assert is_valid is False
    
    is_valid, error = validate_container_id_format("na")
    assert is_valid is False  # Reserved ID


def test_validate_container_list():
    """Test container list validation."""
    is_valid, containers, errors = validate_container_list("CONT001,CONT002")
    assert is_valid is True
    assert containers == ["CONT001", "CONT002"]
    assert errors == []
    
    # Empty list
    is_valid, containers, errors = validate_container_list("")
    assert is_valid is False
    
    # Duplicates
    is_valid, containers, errors = validate_container_list("CONT001,CONT001")
    assert is_valid is False
    assert "Duplicate" in errors[0]


def test_validate_truck_license():
    """Test truck license validation."""
    is_valid, error = validate_truck_license("ABC-123")
    assert is_valid is True
    assert error is None
    
    is_valid, error = validate_truck_license("na")
    assert is_valid is True
    
    is_valid, error = validate_truck_license("")
    assert is_valid is True
    
    # Invalid cases
    is_valid, error = validate_truck_license("A" * 25)  # Too long
    assert is_valid is False
    
    is_valid, error = validate_truck_license("ABC@123")  # Invalid character
    assert is_valid is False


def test_validate_weight_value():
    """Test weight value validation."""
    is_valid, error = validate_weight_value(1000, "kg")
    assert is_valid is True
    assert error is None
    
    # Invalid cases
    is_valid, error = validate_weight_value(0, "kg")
    assert is_valid is False
    
    is_valid, error = validate_weight_value(-100, "kg")
    assert is_valid is False
    
    is_valid, error = validate_weight_value(1000, "invalid")
    assert is_valid is False
    
    is_valid, error = validate_weight_value(200000, "kg")  # Too large
    assert is_valid is False


def test_validate_direction():
    """Test direction validation."""
    for direction in ["in", "out", "none"]:
        is_valid, error = validate_direction(direction)
        assert is_valid is True
        assert error is None
    
    is_valid, error = validate_direction("invalid")
    assert is_valid is False


def test_validate_filename():
    """Test filename validation."""
    is_valid, error = validate_filename("containers.csv")
    assert is_valid is True
    assert error is None
    
    is_valid, error = validate_filename("data.json")
    assert is_valid is True
    
    # Invalid cases
    is_valid, error = validate_filename("")
    assert is_valid is False
    
    is_valid, error = validate_filename("../../../etc/passwd")
    assert is_valid is False
    
    is_valid, error = validate_filename("data.txt")
    assert is_valid is False


# ============================================================================
# DateTime Utility Tests
# ============================================================================

def test_parse_datetime_string():
    """Test datetime string parsing."""
    dt = parse_datetime_string("20240115120000")
    assert dt == datetime(2024, 1, 15, 12, 0, 0)
    
    # Invalid format
    assert parse_datetime_string("2024-01-15") is None
    assert parse_datetime_string("invalid") is None
    assert parse_datetime_string("") is None


def test_datetime_to_string():
    """Test datetime to string conversion."""
    dt = datetime(2024, 1, 15, 12, 30, 45)
    assert datetime_to_string(dt) == "20240115123045"


def test_validate_datetime_string():
    """Test datetime string validation."""
    is_valid, dt, error = validate_datetime_string("20240115120000")
    assert is_valid is True
    assert dt == datetime(2024, 1, 15, 12, 0, 0)
    assert error is None
    
    # Invalid format
    is_valid, dt, error = validate_datetime_string("2024-01-15")
    assert is_valid is False
    assert dt is None
    assert error is not None
    
    # Invalid date
    is_valid, dt, error = validate_datetime_string("20240230120000")  # Feb 30th
    assert is_valid is False


def test_validate_date_range():
    """Test date range validation."""
    is_valid, error = validate_date_range("20240115120000", "20240115180000")
    assert is_valid is True
    assert error is None
    
    # Invalid range (from > to)
    is_valid, error = validate_date_range("20240115180000", "20240115120000")
    assert is_valid is False
    assert "before" in error


def test_get_default_date_range():
    """Test default date range generation."""
    start_dt, end_dt = get_default_date_range()
    assert isinstance(start_dt, datetime)
    assert isinstance(end_dt, datetime)
    assert start_dt < end_dt
    
    # Should be roughly 30 days apart
    diff_days = (end_dt - start_dt).days
    assert 29 <= diff_days <= 31


def test_validate_and_process_date_range():
    """Test date range processing with defaults."""
    # Both provided
    start_dt, end_dt, errors = validate_and_process_date_range(
        "20240115120000", "20240115180000"
    )
    assert len(errors) == 0
    assert start_dt == datetime(2024, 1, 15, 12, 0, 0)
    assert end_dt == datetime(2024, 1, 15, 18, 0, 0)
    
    # None provided (should use defaults)
    start_dt, end_dt, errors = validate_and_process_date_range(None, None)
    assert len(errors) == 0
    assert isinstance(start_dt, datetime)
    assert isinstance(end_dt, datetime)


def test_format_datetime_for_display():
    """Test datetime display formatting."""
    dt = datetime(2024, 1, 15, 12, 30, 45)
    formatted = format_datetime_for_display(dt)
    assert formatted == "2024-01-15 12:30:45"