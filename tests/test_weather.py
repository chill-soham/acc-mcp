import pytest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.weather import getWeather

def test_valid_city():
    result = getWeather("Paris")
    assert "Paris" in result or "Error" not in result

def test_invalid_city():
    result = getWeather("asdfghjkl")
    assert "not found" in result or "Error" in result

def test_empty_city():
    result = getWeather("")
    assert "cannot be empty" in result
