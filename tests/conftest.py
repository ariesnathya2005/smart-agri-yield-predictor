"""
Pytest configuration and fixtures
"""
import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


@pytest.fixture(scope="session")
def project_root_path():
    """Get project root path"""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def data_dir(project_root_path):
    """Get data directory path"""
    return project_root_path / "data"


@pytest.fixture(scope="session")
def model_artifacts_dir(project_root_path):
    """Get model artifacts directory"""
    return project_root_path / "src" / "ml" / "artifacts"
