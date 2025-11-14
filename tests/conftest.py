"""
Configuration for pytest.
"""

import pytest
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


@pytest.fixture(autouse=True)
def reset_singleton():
    """Reset the translator singleton between tests."""
    import src.translator

    src.translator._translator_instance = None
    yield
