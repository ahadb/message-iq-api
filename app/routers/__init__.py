# Routers package

from .summarize import router as summarize_router
from .health import router as health_router
from .debug import router as debug_router

__all__ = [
    "summarize_router",
    "health_router", 
    "debug_router"
]
