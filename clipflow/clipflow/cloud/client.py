import aiohttp
from datetime import datetime
from typing import Optional, List, Dict, Any

from clipflow.cloud.services.encryption import EncryptionService


class CloudClient:
    def __init__(self, server_url: str, token: Optional[str] = None):
        self.server_url = server_url.rstrip("/")
        self.token = token
        self.encryption: Optional[EncryptionService] = None

    def set_password(self, password: str, salt: Optional[bytes] = None) -> None:
        self.encryption = EncryptionService(password, salt)

    async def register(self, email: str, password: str) -> dict:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.server_url}/auth/register",
                json={"email": email, "password": password},
            ) as resp:
                data = await resp.json()
                if resp.status != 200:
                    raise Exception(data.get("detail", "Registration failed"))
                self.token = data["access_token"]
                return data

    async def login(self, email: str, password: str) -> dict:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.server_url}/auth/login",
                json={"email": email, "password": password},
            ) as resp:
                data = await resp.json()
                if resp.status != 200:
                    raise Exception(data.get("detail", "Login failed"))
                self.token = data["access_token"]
                return data

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    async def list_devices(self) -> List[dict]:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.server_url}/devices",
                headers=self._headers(),
            ) as resp:
                return await resp.json()

    async def register_device(self, name: str, device_type: str = "desktop") -> dict:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.server_url}/devices/register",
                json={"name": name, "device_type": device_type},
                headers=self._headers(),
            ) as resp:
                return await resp.json()

    async def push_clips(self, clips: List[Dict[str, Any]]) -> dict:
        encrypted_clips = []
        for clip in clips:
            content = clip.get("content", "")
            encrypted = self.encryption.encrypt(content) if self.encryption else content
            encrypted_clips.append({
                "content_hash": clip.get("content_hash", ""),
                "content_type": clip.get("content_type", "text"),
                "encrypted_content": encrypted,
                "timestamp": clip.get("timestamp", datetime.utcnow().isoformat()),
                "source_app": clip.get("source_app"),
                "source_url": clip.get("source_url"),
                "metadata": clip.get("metadata"),
            })

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.server_url}/sync/push",
                json=encrypted_clips,
                headers=self._headers(),
            ) as resp:
                return await resp.json()

    async def pull_clips(self, since: str) -> List[dict]:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.server_url}/sync/pull",
                json={"since": since},
                headers=self._headers(),
            ) as resp:
                clips = await resp.json()
                if self.encryption:
                    for clip in clips:
                        try:
                            clip["content"] = self.encryption.decrypt(
                                clip.get("encrypted_content", "")
                            )
                        except Exception:
                            clip["content"] = clip.get("encrypted_content", "")
                return clips

    async def sync_status(self) -> dict:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.server_url}/sync/status",
                headers=self._headers(),
            ) as resp:
                return await resp.json()
