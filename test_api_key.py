"""
Test script to verify EURI API key and connectivity
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

EURI_API_KEY = os.getenv("EURI_API_KEY")

print("=" * 60)
print("EURON API KEY DIAGNOSTIC TEST")
print("=" * 60)

# Check 1: API Key exists
if not EURI_API_KEY:
    print("❌ ERROR: EURI_API_KEY not found in .env file")
    print("   Please create a .env file with: EURI_API_KEY=your-key-here")
    exit(1)

print(f"✓ API Key found: {EURI_API_KEY[:20]}...")

# Check 2: API Key format
if not EURI_API_KEY.startswith("euri-"):
    print("⚠️  WARNING: API Key doesn't start with 'euri-'")
    print(f"   Key starts with: {EURI_API_KEY[:10]}")

# Check 3: Try to import euriai
try:
    from euriai.langchain import create_chat_model
    print("✓ euriai library imported successfully")
except ImportError as e:
    print(f"❌ ERROR: Failed to import euriai: {e}")
    print("   Run: pip install euriai")
    exit(1)

# Check 4: Try to create chat model
try:
    print("\n🔄 Attempting to initialize chat model...")
    model = create_chat_model(
        api_key=EURI_API_KEY,
        model="gpt-4.1-nano",
        temperature=0.7
    )
    print("✓ Chat model initialized successfully!")
except Exception as e:
    print(f"❌ ERROR during model initialization: {e}")
    if "401" in str(e) or "Unauthorized" in str(e):
        print("\n   🔐 AUTHENTICATION ISSUE (401)")
        print("   Your API key appears to be invalid or expired:")
        print("   - Go to https://euron.one and verify your API key")
        print("   - Ensure your account is active and has credits")
        print("   - Generate a new API key if needed")
    exit(1)

# Check 5: Try a simple API call
try:
    print("\n🔄 Attempting to call API...")
    response = model.invoke("Hello, are you working?")
    print("✓ API call successful!")
    print(f"   Response: {response.content[:100]}...")
except Exception as e:
    print(f"❌ ERROR during API call: {e}")
    if "401" in str(e):
        print("\n   🔐 AUTHENTICATION ISSUE (401)")
        print("   Your API key is not being accepted by the API")
    exit(1)

print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED! Your API key is working correctly.")
print("=" * 60)
