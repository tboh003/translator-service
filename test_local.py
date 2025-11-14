#!/usr/bin/env python3
"""
Quick test script for the local translator service.
"""

import requests
import json

BASE_URL = "http://localhost:5000"


def test_health():
    """Test health endpoint."""
    print("Testing /health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")


def test_languages():
    """Test languages endpoint."""
    print("Testing /languages endpoint...")
    response = requests.get(f"{BASE_URL}/languages")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")


def test_translate():
    """Test translation endpoint."""
    print("Testing /translate endpoint...")
    data = {
        "q": "Hello, how are you today?",
        "source": "en",
        "target": "cs",
        "format": "text"
    }
    response = requests.post(f"{BASE_URL}/translate", json=data)
    print(f"Status: {response.status_code}")
    print(f"Input: {data['q']}")
    print(f"Translation: {response.json().get('translatedText', 'N/A')}\n")


def test_long_text():
    """Test translation with longer text."""
    print("Testing /translate with longer text...")
    data = {
        "q": "The translator service provides fast and accurate English to Czech translation. It is designed for production use with proper error handling and structured logging.",
        "source": "en",
        "target": "cs",
        "format": "text"
    }
    response = requests.post(f"{BASE_URL}/translate", json=data)
    print(f"Status: {response.status_code}")
    print(f"Input: {data['q']}")
    print(f"Translation: {response.json().get('translatedText', 'N/A')}\n")


if __name__ == "__main__":
    print("=" * 60)
    print("Translator Service - Local Testing")
    print("=" * 60 + "\n")
    
    try:
        test_health()
        test_languages()
        test_translate()
        test_long_text()
        
        print("=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the service.")
        print("Make sure the service is running on http://localhost:5000")
    except Exception as e:
        print(f"ERROR: {e}")
