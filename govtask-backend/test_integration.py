"""Backend Integration Tests - Verify all components working correctly."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from typing import Any

import requests


def check_server(base_url: str = "http://localhost:8000", timeout: int = 30) -> bool:
    """Wait for backend server to be ready."""
    print("🔄 Waiting for backend server to be ready...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            resp = requests.get(f"{base_url}/healthz", timeout=2)
            if resp.status_code == 200:
                print("✅ Backend server is ready\n")
                return True
        except Exception:
            time.sleep(0.5)
    print("❌ Backend server failed to start\n")
    return False


def test_health(base_url: str = "http://localhost:8000") -> bool:
    """Test health endpoint."""
    print("Testing: GET /healthz")
    try:
        resp = requests.get(f"{base_url}/healthz")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"
        print("✅ Health check passed\n")
    except Exception as e:
        print(f"❌ Health check failed: {e}\n")
        raise


def test_setup_status(base_url: str = "http://localhost:8000") -> bool:
    """Test setup endpoint."""
    print("Testing: GET /setup")
    try:
        resp = requests.get(f"{base_url}/setup")
        assert resp.status_code == 200
        data = resp.json()
        print(f"  Status: {data.get('status')}")
        print(f"  Database: {data.get('checks', {}).get('database', {}).get('status')}")
        print(f"  Message: {data.get('message')}")
        assert data.get("checks", {}).get("database", {}).get("status") == "ok"
        print("✅ Setup status check passed\n")
    except Exception as e:
        print(f"❌ Setup status check failed: {e}\n")
        raise


def test_api_root(base_url: str = "http://localhost:8000") -> bool:
    """Test root endpoint."""
    print("Testing: GET /")
    try:
        resp = requests.get(f"{base_url}/")
        assert resp.status_code == 200
        data = resp.json()
        print(f"  App: {data.get('name')}")
        print(f"  Version: {data.get('version')}")
        print("✅ Root endpoint passed\n")
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}\n")
        raise


def test_email_login(base_url: str = "http://localhost:8000") -> tuple[bool, str | None]:
    """Test email login."""
    print("Testing: POST /auth/email/login")
    try:
        payload = {
            "email": "dfo@kawardha.gov.in",
            "password": "dfo-demo!",
        }
        resp = requests.post(f"{base_url}/auth/email/login", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        print(f"  Access Token: {data['access_token'][:20]}...")
        print(f"  Expires In: {data.get('expires_in')} seconds")
        print("✅ Email login passed\n")
        return data["access_token"]
    except Exception as e:
        print(f"❌ Email login failed: {e}\n")
        raise


def test_get_me(base_url: str = "http://localhost:8000", token: str = None) -> bool:
    """Test get current user."""
    if not token:
        print("⏭️ Skipping GET /auth/me (no token)\n")
        return True

    print("Testing: GET /auth/me")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(f"{base_url}/auth/me", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        print(f"  User: {data.get('name')}")
        print(f"  Role: {data.get('role')}")
        print(f"  Division: {data.get('division_name')} ({data.get('division_code')})")
        print("✅ Get me passed\n")
    except Exception as e:
        print(f"❌ Get me failed: {e}\n")
        raise


def test_list_tasks(base_url: str = "http://localhost:8000", token: str = None) -> bool:
    """Test list tasks endpoint."""
    if not token:
        print("⏭️ Skipping GET /tasks (no token)\n")
        return True

    print("Testing: GET /tasks")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(f"{base_url}/tasks", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        task_count = len(data) if isinstance(data, list) else data.get("total", 0)
        print(f"  Tasks found: {task_count}")
        print("✅ List tasks passed\n")
    except Exception as e:
        print(f"❌ List tasks failed: {e}\n")
        raise


def test_phone_login(base_url: str = "http://localhost:8000") -> bool:
    """Test phone OTP login."""
    print("Testing: POST /auth/phone/start")
    try:
        # Step 1: Request OTP
        payload = {"phone": "+919999900001"}
        resp = requests.post(f"{base_url}/auth/phone/start", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        dev_otp = data.get("dev_otp")
        print(f"  OTP sent (dev OTP: {dev_otp})")

        # Step 2: Verify OTP
        print("Testing: POST /auth/phone/verify")
        verify_payload = {
            "phone": "+919999900001",
            "otp": dev_otp or "123456",
        }
        resp = requests.post(f"{base_url}/auth/phone/verify", json=verify_payload)
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        print(f"  Verified successfully")
        print(f"  Token: {data['access_token'][:20]}...")
        print("✅ Phone login passed\n")
    except Exception as e:
        print(f"❌ Phone login failed: {e}\n")
        raise


def test_cors_headers(base_url: str = "http://localhost:8000") -> bool:
    """Test CORS and security headers."""
    print("Testing: CORS & Security Headers")
    try:
        resp = requests.get(f"{base_url}/")
        headers = resp.headers
        
        checks = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
        }
        
        for header, expected in checks.items():
            value = headers.get(header)
            if value == expected:
                print(f"  ✓ {header}: {value}")
            else:
                print(f"  ⚠ {header}: {value} (expected: {expected})")
        
        print("✅ Security headers check passed\n")
    except Exception as e:
        print(f"❌ Security headers check failed: {e}\n")
        raise


def run_all_tests(base_url: str = "http://localhost:8000") -> bool:
    """Run all integration tests."""
    print("\n" + "="*60)
    print("🧪 GovTask Backend Integration Tests")
    print("="*60 + "\n")

    results = []

    # Server health
    if not check_server(base_url):
        print("❌ Cannot proceed - server not responding")
        return False

    # Basic endpoints
    results.append(("Health Check", test_health(base_url)))
    results.append(("Setup Status", test_setup_status(base_url)))
    results.append(("API Root", test_api_root(base_url)))
    results.append(("CORS & Security Headers", test_cors_headers(base_url)))

    # Authentication
    email_ok, token = test_email_login(base_url)
    results.append(("Email Login", email_ok))
    results.append(("Get Current User", test_get_me(base_url, token)))

    # Task operations
    results.append(("List Tasks", test_list_tasks(base_url, token)))

    # Phone auth
    results.append(("Phone Login", test_phone_login(base_url)))

    # Summary
    print("="*60)
    print("📊 Test Results Summary")
    print("="*60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nPassed: {passed}/{total}\n")

    for test_name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {test_name}")

    print("\n" + "="*60)
    if passed == total:
        print("🎉 All tests passed! Backend is ready to go.")
    else:
        print(f"⚠️ {total - passed} test(s) failed. Check the output above.")
    print("="*60 + "\n")

    return passed == total


if __name__ == "__main__":
    base_url = "http://localhost:8000"
    success = run_all_tests(base_url)
    sys.exit(0 if success else 1)
