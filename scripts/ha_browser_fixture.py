"""Start a disposable localhost Home Assistant instance for the browser test."""

import asyncio
import logging
import os
from pathlib import Path
import signal
import socket
from tempfile import TemporaryDirectory

from homeassistant.auth.const import GROUP_ID_ADMIN
from homeassistant.components.onboarding import STORAGE_KEY, STORAGE_VERSION, OnboardingStorage
from homeassistant.components.onboarding.const import STEPS
from homeassistant.core import HomeAssistant

from scripts import ha_demo

USERNAME = "heating_browser_test"


async def run(password: str) -> None:
    with socket.socket() as sock:
        sock.bind((ha_demo.HOST, 0))
        ha_demo.PORT = sock.getsockname()[1]
    ha_demo.DEMO_URL = f"http://{ha_demo.HOST}:{ha_demo.PORT}"
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for signum in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(signum, stop.set)
    with TemporaryDirectory(prefix="ha-heating-browser-") as directory:
        cfg = ha_demo.prepare(Path(directory), serve=True)
        hass = HomeAssistant(directory)
        try:
            # Provision the fixture and let the browser use HA's real sign-in flow.
            onboarding = OnboardingStorage(hass, STORAGE_VERSION, STORAGE_KEY, private=True)
            await onboarding.async_save({"done": list(STEPS)})
            await ha_demo.setup_core(hass, cfg, serve=True)
            provider = hass.auth.get_auth_provider("homeassistant", None)
            await provider.async_add_auth(USERNAME, password)
            credentials = await provider.async_get_or_create_credentials({"username": USERNAME})
            user = await hass.auth.async_create_user("Heating Test Owner", group_ids=[GROUP_ID_ADMIN])
            await hass.auth.async_link_user(user, credentials)
            ha_demo.require(user.is_owner, "The browser fixture must have its own owner.")
            await ha_demo.setup_simulation(hass)
            await ha_demo.verify_loopback_http(hass)
            print(f"HEATING_BROWSER_READY {ha_demo.DEMO_URL}", flush=True)
            await stop.wait()
        finally:
            await hass.async_stop(force=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s · %(message)s")
    asyncio.run(run(os.environ["HEATING_TEST_PASSWORD"]))
