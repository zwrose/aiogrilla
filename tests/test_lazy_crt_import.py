"""awscrt.mqtt and awsiot are imported on first connect, not when aiogrilla is imported.

Each test runs in a fresh interpreter: the test session has already imported awscrt.mqtt,
and a module that is already loaded cannot be made to fail its import.
"""

import subprocess
import sys
import textwrap


def _run(code: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", textwrap.dedent(code)],
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_import_does_not_load_awscrt_mqtt_or_awsiot() -> None:
    result = _run(
        """
        import sys
        import aiogrilla
        loaded = [m for m in sys.modules if m == "awscrt.mqtt" or m.startswith("awsiot")]
        assert not loaded, loaded
        """
    )
    assert result.returncode == 0, result.stderr


def test_broken_awscrt_mqtt_raises_dependency_error_on_connect() -> None:
    # A None entry in sys.modules makes `import awscrt.mqtt` raise ImportError, as a stale
    # in-memory awscrt does after an on-disk upgrade.
    result = _run(
        """
        import asyncio
        import datetime as dt
        import sys
        sys.modules["awscrt.mqtt"] = None

        import aiogrilla
        from aiogrilla.auth import Credentials
        from aiogrilla.mqtt import IotStream

        async def main():
            stream = IotStream(asyncio.get_running_loop(), "client-id")
            creds = Credentials("AKIA", "secret", "token", dt.datetime.now(dt.UTC))
            try:
                await stream.async_connect(creds)
            except aiogrilla.GrillaDependencyError as err:
                assert isinstance(err.__cause__, ImportError), repr(err.__cause__)
                assert isinstance(err, aiogrilla.GrillaError)
                assert not isinstance(err, aiogrilla.GrillaConnectionError)
                print("raised")
            else:
                raise AssertionError("connect did not raise")

        asyncio.run(main())
        """
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "raised"
