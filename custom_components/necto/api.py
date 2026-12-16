"""Minimal client for the Necto cloud API (same API the Necto Sensor app uses)."""
from __future__ import annotations

import aiohttp

from .const import API_BASE


class NectoError(Exception):
    """Generic API/connection failure."""


class NectoAuthError(NectoError):
    """Bad credentials."""


class NectoApi:
    def __init__(self, session: aiohttp.ClientSession, email: str, password: str) -> None:
        self._session = session
        self._email = email
        self._password = password
        self._token: str | None = None

    async def login(self) -> None:
        try:
            async with self._session.post(
                f"{API_BASE}/login",
                json={"email": self._email, "password": self._password},
                timeout=aiohttp.ClientTimeout(total=20),
            ) as resp:
                if resp.status in (401, 403, 422):
                    raise NectoAuthError("Invalid email or password")
                if resp.status != 200:
                    raise NectoError(f"Login failed: HTTP {resp.status}")
                self._token = (await resp.json()).get("token")
        except aiohttp.ClientError as err:
            raise NectoError(str(err)) from err
        if not self._token:
            raise NectoError("Login response had no token")

    async def get_devices(self) -> list[dict]:
        if not self._token:
            await self.login()
        for attempt in (1, 2):
            try:
                async with self._session.get(
                    f"{API_BASE}/devices",
                    headers={"Authorization": f"Bearer {self._token}", "Accept": "application/json"},
                    timeout=aiohttp.ClientTimeout(total=20),
                ) as resp:
                    if resp.status == 401 and attempt == 1:
                        await self.login()  # token expired: re-login once
                        continue
                    if resp.status != 200:
                        raise NectoError(f"Devices failed: HTTP {resp.status}")
                    return await resp.json()
            except aiohttp.ClientError as err:
                raise NectoError(str(err)) from err
        raise NectoError("Unreachable")
