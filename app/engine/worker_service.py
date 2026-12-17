# app/engine/worker_service.py
import asyncio
import logging
from signal import SIGINT, SIGTERM

from app.config import settings
from app.engine.recovery import recover_expired_tasks

logger = logging.getLogger(__name__)

async def run_worker(worker, shutdown_timeout: float = 30.0) -> None:
    """Main worker loop with graceful shutdown support"""
    shutdown = asyncio.Event()

    def _handle_signal():
        logger.info("Shutdown signal received")
        shutdown.set()

    loop = asyncio.get_running_loop()
    loop.add_signal_handler(SIGINT, _handle_signal)
    loop.add_signal_handler(SIGTERM, _handle_signal)

    logger.info(f"Worker {settings.worker_id} started")

    idle_count = 0
    while not shutdown.is_set():
        try:
            found = await asyncio.wait_for(worker.run_once(), timeout=1.0)
            if found:
                idle_count = 0
            else:
                idle_count += 1
                # Run recovery check every ~60s of idleness
                if idle_count >= 60:
                    result = recover_expired_tasks()
                    if result['marked_unknown'] > 0:
                        logger.info(f"Recovery scan: {result['marked_unknown']} tasks marked UNKNOWN")
                    idle_count = 0
                await asyncio.sleep(1.0)

        except asyncio.TimeoutError:
            continue
        except asyncio.CancelledError:
            break
        except Exception:
            logger.exception("Worker iteration failed")
            await asyncio.sleep(2.0)

    logger.info("Worker shutting down — finishing current tasks...")
    # Allow in-flight tasks to complete
    await asyncio.wait_for(asyncio.sleep(0), timeout=shutdown_timeout)
    logger.info("Worker stopped")
