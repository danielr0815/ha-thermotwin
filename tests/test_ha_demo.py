"""Verify the isolated Home Assistant demo listener and its HTTP trial state."""

import asyncio
from datetime import timedelta
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from aiohttp import ClientSession
from homeassistant.components.http import config as http_config
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from scripts import ha_demo


class DemoHTTPTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        config_dir = Path(directory.name)
        self.config = ha_demo.prepare(config_dir, serve=True)
        self.hass = HomeAssistant(str(config_dir))
        self.addAsyncCleanup(self.hass.async_stop, force=True)

    def _reserve_loopback(self) -> socket.socket:
        try:
            listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.addCleanup(listener.close)
            listener.bind((ha_demo.HOST, 0))
            listener.listen()
        except PermissionError as error:
            self.skipTest(f"Local loopback sockets are unavailable: {error}")
        return listener

    async def test_native_frontend_remains_serving_after_trial_window(self) -> None:
        listener = self._reserve_loopback()
        port = listener.getsockname()[1]
        listener.close()
        with (
            patch.object(ha_demo, "PORT", port),
            patch.object(http_config, "AUTO_REVERT_DELAY", timedelta(milliseconds=100)),
        ):
            await ha_demo.setup_core(self.hass, self.config, serve=True)
            await ha_demo.setup_simulation(self.hass)
            await ha_demo.verify_loopback_http(self.hass)
            await asyncio.sleep(0.2)
            await ha_demo.verify_loopback_http(self.hass)
        stored = await http_config.HTTPConfigStore(self.hass).async_activate_config()
        self.assertEqual(stored["server_host"], [ha_demo.HOST])
        self.assertEqual(stored["server_port"], port)
        self.assertTrue(self.hass.is_running)
        async with (
            ClientSession() as session,
            session.get(f"http://{ha_demo.HOST}:{port}/api/onboarding") as response,
        ):
            self.assertEqual(response.status, 200)
            self.assertIn({"step": "user", "done": False}, await response.json())

    async def test_occupied_port_aborts_before_http_startup(self) -> None:
        listener = self._reserve_loopback()
        port = listener.getsockname()[1]
        with (
            patch.object(ha_demo, "PORT", port),
            self.assertRaisesRegex(HomeAssistantError, "Failed to create HTTP server"),
        ):
            await ha_demo.setup_core(self.hass, self.config, serve=True)
        self.assertNotIn("http", self.hass.config.components)
        store = await http_config.async_get_and_load_store(self.hass)
        self.assertIsNone(store.pending)
        self.assertIsNone(store.revert_deadline)
