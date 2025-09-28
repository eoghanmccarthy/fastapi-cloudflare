import httpx
import os

class SimpleD1Client:
    def __init__(self):
        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        api_token = os.getenv("CLOUDFLARE_API_TOKEN")
        database_id = os.getenv("D1_DATABASE_ID")

        # Use the global config variables
        if not all([account_id, api_token, database_id]):
            raise ValueError("Missing Cloudflare credentials")

        self.url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/d1/database/{database_id}/query"
        self.headers = {
            "Authorization": f"Bearer {api_token}",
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

    async def execute_query(self, sql: str, params: list = None):
        """Execute any SQL query on D1 database"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            payload = {
                "sql": sql,
                "params": params or []
            }

            response = await client.post(
                self.url,
                headers=self.headers,
                json=payload
            )

            if response.status_code != 200:
                error_detail = response.text
                print(f"D1 API Error: {response.status_code} - {error_detail}")
                raise Exception(f"Database query failed: {response.status_code}")

            result = response.json()

            if not result.get("success", False):
                print(f"D1 Query Failed: {result}")
                raise Exception(f"Query execution failed: {result.get('errors', 'Unknown error')}")

            return result["result"]