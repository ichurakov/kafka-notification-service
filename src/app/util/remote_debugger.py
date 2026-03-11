import logging
import os

logger = logging.getLogger(__name__)


def activate_remote_debug_if_possible() -> bool:
    is_remote_debug = os.getenv("APP_REMOTE_DEBUG") == "1"
    if is_remote_debug:
        logger.debug("Remote debugging enabled")
        import pydevd_pycharm
        pydevd_pycharm.settrace(
            os.getenv("APP_REMOTE_DEBUG_HOST", "host.docker.internal"),
            port=os.getenv("APP_REMOTE_DEBUG_PORT", 12345),
            stdout_to_server=True,
            stderr_to_server=True,
            suspend=False,
        )
    else:
        logger.debug("Remote debugging disabled")

    return is_remote_debug
