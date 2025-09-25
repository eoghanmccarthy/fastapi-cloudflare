from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import httpx
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="FastAPI Cloudflare", version="1.0.0")

# Cloudflare D1 configuration
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
D1_DATABASE_ID = os.getenv("D1_DATABASE_ID")

if not all([CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, D1_DATABASE_ID]):
    print("WARNING: Missing Cloudflare environment variables!")


class SimpleD1Client:
    def __init__(self):
        # Use the global config variables
        if not all([CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, D1_DATABASE_ID]):
            raise ValueError("Missing Cloudflare credentials")

        self.url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/d1/database/{D1_DATABASE_ID}/query"
        self.headers = {
            "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
            "Content-Type": "application/json"
        }

    async def test_connection(self):
        """Simple connection test - just run SELECT 1"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                self.url,
                headers=self.headers,
                json={"sql": "SELECT 1"}
            )

            if response.status_code != 200:
                raise Exception(f"D1 API returned {response.status_code}")

            result = response.json()
            if not result.get("success"):
                raise Exception("D1 query failed")

            return True

# Dependency injection
def get_d1_client():
    if not all([CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, D1_DATABASE_ID]):
        raise HTTPException(
            status_code=500,
            detail="Server configuration error: Missing Cloudflare credentials"
        )
    print("get_d1_client")
    # return CloudflareD1Client()


@app.get("/")
def read_root():
    return {
        "message": "FastAPI Cloudflare Backend is running!",
        "status": "running",
    }


# Usage in your health check:
@app.get("/health")
async def health_check():
    try:
        client = SimpleD1Client()
        await client.test_connection()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Health check failed: {str(e)}")