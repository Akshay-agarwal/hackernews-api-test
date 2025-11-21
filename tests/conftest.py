"""
Pytest configuration and shared fixtures for HackerNews API tests
"""

import pytest
import logging
import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

@pytest.fixture(scope="session")
def configure_logging():
    """Configure logging for test session"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def pytest_configure(config):
    """Pytest configuration hook"""
    # Add custom markers
    config.addinivalue_line(
        "markers", "smoke: mark test as a smoke test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "edge_case: mark test as an edge case test"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    # Auto-mark tests based on class name
    for item in items:
        if "EdgeCase" in item.nodeid:
            item.add_marker(pytest.mark.edge_case)
        if "Integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)

