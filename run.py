
# run.py

import uvicorn

from backend.core.config import get_settings
from backend.utils.logging import setup_logging


if __name__ == "__main__":
    logger = setup_logging()
    project_name = get_settings().PROJECT_NAME

    logger.info("=" * 60)
    logger.info("%s Application Starting", project_name)
    logger.info("=" * 60)

    try:
        uvicorn.run(
            "backend.api.main:app",
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="warning",
        )

    except KeyboardInterrupt:
        logger.info("Application stopped by user")

    except Exception:
        logger.exception("Application crashed")
        raise

    finally:
        logger.info("=" * 60)
        logger.info("%s Application Shutdown", project_name)
        logger.info("=" * 60)
