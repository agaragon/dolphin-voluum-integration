import httpx
from typing import Dict, Any, Optional
import json
from cryptography.fernet import Fernet
import os


class APIClient:
    """Generic API client for fetching data from sources"""
    
    def __init__(self, url: str, auth_type: str, credentials: Dict[str, Any], headers: Optional[Dict[str, str]] = None):
        self.url = url
        self.auth_type = auth_type
        self.credentials = credentials
        self.headers = headers or {}
        self._setup_auth()
    
    def _setup_auth(self):
        """Setup authentication headers based on auth_type"""
        if self.auth_type == "api_key":
            key_name = self.credentials.get("key_name", "X-API-Key")
            self.headers[key_name] = self.credentials.get("api_key", "")
        elif self.auth_type == "bearer":
            self.headers["Authorization"] = f"Bearer {self.credentials.get('token', '')}"
        elif self.auth_type == "basic":
            import base64
            username = self.credentials.get("username", "")
            password = self.credentials.get("password", "")
            credentials_str = f"{username}:{password}"
            encoded = base64.b64encode(credentials_str.encode()).decode()
            self.headers["Authorization"] = f"Basic {encoded}"
    
    async def fetch(self, endpoint: str = "", params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Fetch data from API endpoint"""
        url = f"{self.url.rstrip('/')}/{endpoint.lstrip('/')}" if endpoint else self.url
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers, params=params, timeout=30.0)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                raise Exception(f"API request failed: {str(e)}")
    
    async def post(self, endpoint: str = "", data: Optional[Dict[str, Any]] = None, 
                   json_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """POST data to API endpoint"""
        url = f"{self.url.rstrip('/')}/{endpoint.lstrip('/')}" if endpoint else self.url
        
        async with httpx.AsyncClient() as client:
            try:
                if json_data:
                    response = await client.post(url, headers=self.headers, json=json_data, timeout=30.0)
                else:
                    response = await client.post(url, headers=self.headers, data=data, timeout=30.0)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                raise Exception(f"API request failed: {str(e)}")

