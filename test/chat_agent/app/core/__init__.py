# from .config_dev import settings
# from .config_prod import settings
from .logging import setup_logging

import os

if os.getenv("ENV", "dev") == "prod":
    from .config_prod import settings
else:
    from .config_dev import settings

__all__ = ["settings", "setup_logging"]