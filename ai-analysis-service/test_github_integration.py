"""
Test GitHub Integration
----------------------
Test script for GitHub repository integration and code-aware analysis.

This script demonstrates:
1. Connecting to a GitHub repository
2. Generating code context
3. Listing available contexts
4. Analyzing incidents with code context
5. Deleting contexts

Run with: python test_github_integration.py
"""

import asyncio
import httpx
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8001"
TEST_REPO = "octocat/Hello-World"  # GitHub's example repository (small public repo)
TEST_BRANCH = "master"  # octocat/Hello-World uses 'master' as default branch


async def test_connect_repository():
    """Test connecting to a GitHub repository"""
    print("\n" + "=" * 60)
    print("TEST 1: Connect to GitHub Repository")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/repositories/connect",
                json={
                    "repo": TEST_REPO,
                    "token": None,  # No token needed for public repos
                    "branch": TEST_BRANCH
                },
                timeout=60.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS!")
                print(f"   Repository: {result['repo_name']}")
                print(f"   Files Processed: {result['files_processed']}")
                print(f"   Context File: {result['context_file']}")
                print(f"   Message: {result['message']}")
                return True
            else:
                print(f"❌ FAILED: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
                
        except httpx.TimeoutException:
            print("❌ FAILED: Request timeout (repository might be large)")
            return False
        except Exception as e:
            print(f"❌ FAILED: {e}")
            return False


async def test_list_contexts():
    """Test listing available contexts"""
    print("\n" + "=" * 60)
    print("TEST 2: List Available Contexts")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{BASE_URL}/repositories/contexts",
                timeout=10.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS!")
                print(f"   Total Contexts: {result['total']}")
                
                if result['contexts']:
                    print("\n   Available Contexts:")
                    for ctx in result['contexts']:
                        print(f"   - {ctx['repo_name']}")
                        print(f"     * Size: {ctx['size']:,} bytes")
                        print(f"     * Created: {ctx['created_at']}")
                        print(f"     * Updated: {ctx['updated_at']}")
                else:
                    print("   No contexts available yet")
                
                return True
            else:
                print(f"❌ FAILED: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ FAILED: {e}")
            return False


async def test_analyze_without_context():
    """Test analysis without code context"""
    print("\n" + "=" * 60)
    print("TEST 3: Analyze Incident WITHOUT Code Context")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/analyze",
                json={
                    "incident_id": 1,
                    "incident_title": "Database connection timeout",
                    "incident_description": "Multiple connection timeout errors",
                    "logs": [
                        {
                            "id": 1,
                            "message": "Connection timeout in database.py line 45",
                            "log_level": "ERROR",
                            "endpoint": "/api/users",
                            "created_at": datetime.now().isoformat(),
                            "stack_trace": None
                        },
                        {
                            "id": 2,
                            "message": "Database pool exhausted",
                            "log_level": "ERROR",
                            "endpoint": "/api/users",
                            "created_at": datetime.now().isoformat(),
                            "stack_trace": None
                        }
                    ]
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS!")
                print(f"\n   Summary: {result['summary']}")
                print(f"\n   Root Cause: {result['root_cause']}")
                print(f"\n   Suggested Fix:\n{result['suggested_fix']}")
                print(f"\n   Confidence: {result['confidence']}")
                print(f"   Model: {result['model_used']}")
                
                # Note: No code-specific suggestions
                print("\n   ⚠️ Note: No code-specific suggestions (no context used)")
                return True
            else:
                print(f"❌ FAILED: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ FAILED: {e}")
            return False


async def test_analyze_with_context():
    """Test analysis with code context"""
    print("\n" + "=" * 60)
    print("TEST 4: Analyze Incident WITH Code Context")
    print("=" * 60)
    
    repo_name = f"{TEST_REPO_OWNER}/{TEST_REPO_NAME}"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/analyze-with-context",
                json={
                    "incident_id": 2,
                    "incident_title": "Database connection timeout",
                    "incident_description": "Multiple connection timeout errors",
                    "repo_name": repo_name,  # Use code context
                    "logs": [
                        {
                            "id": 3,
                            "message": f"Connection timeout in {TEST_REPO_NAME}/database.py line 45",
                            "log_level": "ERROR",
                            "endpoint": "/api/users",
                            "created_at": datetime.now().isoformat(),
                            "stack_trace": f"File \"{TEST_REPO_NAME}/database.py\", line 45, in connect\n  pool.get_connection(timeout=5)"
                        },
                        {
                            "id": 4,
                            "message": "Database pool exhausted in database.py",
                            "log_level": "ERROR",
                            "endpoint": "/api/users",
                            "created_at": datetime.now().isoformat(),
                            "stack_trace": None
                        }
                    ]
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS!")
                print(f"\n   Summary: {result['summary']}")
                print(f"\n   Root Cause: {result['root_cause']}")
                print(f"\n   Suggested Fix:\n{result['suggested_fix']}")
                print(f"\n   Confidence: {result['confidence']}")
                print(f"   Model: {result['model_used']}")
                
                # Check for code-specific suggestions
                if "Code-Specific Suggestions" in result['suggested_fix']:
                    print("\n   ✅ Code-specific suggestions included!")
                else:
                    print("\n   ⚠️ No code-specific suggestions (might need better file matching)")
                
                return True
            else:
                print(f"❌ FAILED: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ FAILED: {e}")
            return False


async def test_delete_context():
    """Test deleting a context"""
    print("\n" + "=" * 60)
    print("TEST 5: Delete Repository Context")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.delete(
                f"{BASE_URL}/repositories/{TEST_REPO_OWNER}/{TEST_REPO_NAME}",
                timeout=10.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS!")
                print(f"   {result['message']}")
                return True
            elif response.status_code == 404:
                print(f"⚠️ Context not found (might have been deleted already)")
                return True
            else:
                print(f"❌ FAILED: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ FAILED: {e}")
            return False


async def test_health_check():
    """Test service health"""
    print("\n" + "=" * 60)
    print("PRE-TEST: Health Check")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{BASE_URL}/health",
                timeout=5.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Service is healthy")
                print(f"   Status: {result['status']}")
                print(f"   Service: {result['service']}")
                print(f"   AI Model: {result['ai_model']}")
                return True
            else:
                print(f"❌ Service unhealthy: {response.status_code}")
                return False
                
        except httpx.ConnectError:
            print(f"❌ Cannot connect to service at {BASE_URL}")
            print(f"   Make sure the service is running:")
            print(f"   cd ai-analysis-service")
            print(f"   uvicorn main:app --reload --port 8001")
            return False
        except Exception as e:
            print(f"❌ Health check failed: {e}")
            return False


async def run_all_tests():
    """Run all tests in sequence"""
    print("\n" + "=" * 60)
    print("🧪 GitHub Integration Test Suite")
    print("=" * 60)
    print(f"Testing against: {BASE_URL}")
    print(f"Test Repository: {TEST_REPO_OWNER}/{TEST_REPO_NAME}")
    
    # Check service health first
    if not await test_health_check():
        print("\n❌ Service is not available. Aborting tests.")
        return
    
    # Run tests
    tests = [
        ("Connect Repository", test_connect_repository),
        ("List Contexts", test_list_contexts),
        ("Analyze Without Context", test_analyze_without_context),
        ("Analyze With Context", test_analyze_with_context),
        ("Delete Context", test_delete_context),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {e}")
            results.append((name, False))
        
        # Wait between tests
        await asyncio.sleep(1)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️ {total - passed} test(s) failed")


if __name__ == "__main__":
    try:
        asyncio.run(run_all_tests())
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test suite failed: {e}")
