"""
AI Analysis Service Test Script
-------------------------------
Test the AI analysis service with sample incident data.

Usage:
    python test_ai_service.py
"""

import requests
import json
from datetime import datetime

# Service URL
BASE_URL = "http://127.0.0.1:8001"


def test_health():
    """Test health check endpoint"""
    print("\n🏥 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        response.raise_for_status()
        data = response.json()
        print(f"✅ Health check passed")
        print(f"   Status: {data['status']}")
        print(f"   Service: {data['service']}")
        print(f"   AI Model: {data['ai_model']}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False


def test_database_errors():
    """Test analysis with database connection errors"""
    print("\n🔍 Testing database error analysis...")
    
    request = {
        "incident_id": 1,
        "incident_title": "High error rate on /api/checkout endpoint",
        "incident_description": "Detected 25 database timeout errors in 2 minutes",
        "logs": [
            {
                "id": 1,
                "message": "Database connection timeout after 30 seconds",
                "log_level": "ERROR",
                "endpoint": "/api/checkout",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 2,
                "message": "Connection pool exhausted, waiting for available connection",
                "log_level": "ERROR",
                "endpoint": "/api/checkout",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 3,
                "message": "Failed to acquire database connection from pool",
                "log_level": "ERROR",
                "endpoint": "/api/checkout",
                "created_at": datetime.now().isoformat()
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/analyze", json=request)
        response.raise_for_status()
        result = response.json()
        
        print(f"✅ Analysis successful")
        print(f"\n📊 Results:")
        print(f"   Incident ID: {result['incident_id']}")
        print(f"   Summary: {result['summary']}")
        print(f"   Root Cause: {result['root_cause']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        print(f"\n🔧 Suggested Fix:")
        for line in result['suggested_fix'].split('\n'):
            print(f"   {line}")
        
        return True
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        if hasattr(e, 'response'):
            print(f"   Response: {e.response.text}")
        return False


def test_auth_errors():
    """Test analysis with authentication errors"""
    print("\n🔍 Testing authentication error analysis...")
    
    request = {
        "incident_id": 2,
        "incident_title": "Authentication failures on /api/login",
        "incident_description": "Detected 15 authentication errors",
        "logs": [
            {
                "id": 10,
                "message": "Invalid JWT token: signature verification failed",
                "log_level": "ERROR",
                "endpoint": "/api/login",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 11,
                "message": "Token expired at 2024-04-27T10:00:00",
                "log_level": "ERROR",
                "endpoint": "/api/login",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 12,
                "message": "Unauthorized: missing authentication token",
                "log_level": "ERROR",
                "endpoint": "/api/profile",
                "created_at": datetime.now().isoformat()
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/analyze", json=request)
        response.raise_for_status()
        result = response.json()
        
        print(f"✅ Analysis successful")
        print(f"\n📊 Results:")
        print(f"   Summary: {result['summary']}")
        print(f"   Root Cause: {result['root_cause']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        
        return True
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return False


def test_rate_limit_errors():
    """Test analysis with rate limiting errors"""
    print("\n🔍 Testing rate limit error analysis...")
    
    request = {
        "incident_id": 3,
        "incident_title": "Rate limiting triggered on API",
        "incident_description": "Too many requests detected",
        "logs": [
            {
                "id": 20,
                "message": "Rate limit exceeded: 429 Too Many Requests",
                "log_level": "ERROR",
                "endpoint": "/api/data",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 21,
                "message": "Client exceeded rate limit of 100 requests per minute",
                "log_level": "ERROR",
                "endpoint": "/api/data",
                "created_at": datetime.now().isoformat()
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/analyze", json=request)
        response.raise_for_status()
        result = response.json()
        
        print(f"✅ Analysis successful")
        print(f"   Summary: {result['summary']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        
        return True
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return False


def test_list_models():
    """Test list models endpoint"""
    print("\n🤖 Testing list models...")
    
    try:
        response = requests.get(f"{BASE_URL}/models")
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Models listed")
        print(f"   Current model: {data['current_model']}")
        print(f"\n   Available models:")
        for model in data['available_models']:
            print(f"   - {model['name']}: {model['description']} ({model['status']})")
        
        return True
    except Exception as e:
        print(f"❌ List models failed: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 AI Analysis Service Test Suite")
    print("=" * 60)
    
    # Check if service is running
    if not test_health():
        print("\n⚠️  Service not running. Start with:")
        print("   cd ai-analysis-service")
        print("   uvicorn main:app --reload --port 8001")
        return
    
    # Run tests
    tests = [
        test_list_models,
        test_database_errors,
        test_auth_errors,
        test_rate_limit_errors
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        if test():
            passed += 1
        else:
            failed += 1
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📈 Test Summary")
    print("=" * 60)
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {passed + failed}")
    print("=" * 60)


if __name__ == "__main__":
    main()
