#!/usr/bin/env python3
"""
Direct FantasyData Website Testing
Tests if FantasyData website is accessible and what kind of response we get
"""

import httpx
import asyncio
from bs4 import BeautifulSoup
import os

async def test_fantasydata_direct():
    """Test direct access to FantasyData website"""
    print("🔍 DIRECT FANTASYDATA WEBSITE TESTING")
    print("=" * 60)
    
    LOGIN_URL = "https://fantasydata.com/account/login"
    LEADERS_URL = "https://fantasydata.com/nfl/fantasy-football-leaders"
    
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        
        # Test 1: Check if login page is accessible
        print("\n1️⃣ Testing FantasyData login page accessibility")
        try:
            response = await client.get(LOGIN_URL)
            print(f"   Status Code: {response.status_code}")
            print(f"   Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("   ✅ Login page is accessible")
                
                # Parse HTML to check for login form
                soup = BeautifulSoup(response.text, 'html.parser')
                title = soup.find('title')
                if title:
                    print(f"   🏷️ Page Title: {title.get_text().strip()}")
                
                # Look for login form elements
                email_input = soup.find('input', {'name': 'Email'}) or soup.find('input', {'type': 'email'})
                password_input = soup.find('input', {'name': 'Password'}) or soup.find('input', {'type': 'password'})
                csrf_token = soup.find('input', {'name': '__RequestVerificationToken'})
                
                print(f"   📋 Email input found: {'Yes' if email_input else 'No'}")
                print(f"   📋 Password input found: {'Yes' if password_input else 'No'}")
                print(f"   📋 CSRF token found: {'Yes' if csrf_token else 'No'}")
                
                if csrf_token:
                    print(f"   🔑 CSRF Token value: {csrf_token.get('value', 'No value')[:50]}...")
                
            else:
                print(f"   ❌ Login page not accessible: HTTP {response.status_code}")
                print(f"   Response text (first 500 chars): {response.text[:500]}")
                
        except Exception as e:
            print(f"   💥 Exception accessing login page: {str(e)}")
        
        # Test 2: Check if leaders page is accessible (might redirect to login)
        print("\n2️⃣ Testing FantasyData leaders page accessibility")
        try:
            response = await client.get(LEADERS_URL)
            print(f"   Status Code: {response.status_code}")
            print(f"   Final URL: {response.url}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                title = soup.find('title')
                if title:
                    print(f"   🏷️ Page Title: {title.get_text().strip()}")
                
                # Check if we got redirected to login
                if "login" in str(response.url).lower() or "sign" in str(response.url).lower():
                    print("   🔄 Redirected to login page (authentication required)")
                else:
                    print("   ✅ Leaders page accessible without login")
                    
            else:
                print(f"   ❌ Leaders page not accessible: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   💥 Exception accessing leaders page: {str(e)}")
        
        # Test 3: Try login with credentials
        print("\n3️⃣ Testing login with provided credentials")
        
        FANTASYDATA_USERNAME = os.environ.get("FANTASYDATA_USERNAME")
        FANTASYDATA_PASSWORD = os.environ.get("FANTASYDATA_PASSWORD")
        
        if not FANTASYDATA_USERNAME or not FANTASYDATA_PASSWORD:
            print("   ❌ No credentials found in environment")
            return
            
        print(f"   📧 Username: {FANTASYDATA_USERNAME}")
        print(f"   🔒 Password: {'*' * len(FANTASYDATA_PASSWORD)}")
        
        try:
            # Get login page first
            login_response = await client.get(LOGIN_URL)
            if login_response.status_code != 200:
                print(f"   ❌ Cannot access login page: HTTP {login_response.status_code}")
                return
                
            # Parse for CSRF token
            soup = BeautifulSoup(login_response.text, 'html.parser')
            csrf_token = soup.find('input', {'name': '__RequestVerificationToken'})
            
            form_data = {
                "Email": FANTASYDATA_USERNAME,
                "Password": FANTASYDATA_PASSWORD,
                "RememberMe": "true",
            }
            
            if csrf_token:
                form_data["__RequestVerificationToken"] = csrf_token.get('value')
                print("   🔑 Using CSRF token for login")
            else:
                print("   ⚠️ No CSRF token found, proceeding without it")
            
            # Attempt login
            login_post_response = await client.post(LOGIN_URL, data=form_data)
            print(f"   Login POST Status: {login_post_response.status_code}")
            print(f"   Login POST URL: {login_post_response.url}")
            
            if login_post_response.status_code == 200:
                # Check if login was successful by trying to access protected page
                test_response = await client.get(LEADERS_URL)
                print(f"   Protected page test: HTTP {test_response.status_code}")
                
                if "login" not in str(test_response.url).lower():
                    print("   ✅ Login appears successful!")
                    
                    # Try to parse some data
                    soup = BeautifulSoup(test_response.text, 'html.parser')
                    table = soup.find('table')
                    if table:
                        rows = table.find_all('tr')
                        print(f"   📊 Found table with {len(rows)} rows")
                    else:
                        print("   📊 No data table found on leaders page")
                else:
                    print("   ❌ Login failed - still redirected to login page")
            else:
                print(f"   ❌ Login POST failed: HTTP {login_post_response.status_code}")
                print(f"   Response text (first 300 chars): {login_post_response.text[:300]}")
                
        except Exception as e:
            print(f"   💥 Exception during login attempt: {str(e)}")

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    
    asyncio.run(test_fantasydata_direct())