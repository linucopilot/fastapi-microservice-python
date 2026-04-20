from fastapi import FastAPI

from api.gateway_api import router as gateway_router
from services.gateway_service import GatewayService
from core.common import common_lib


def create_app() -> FastAPI:
    app = FastAPI(title="API Gateway")
    app.state.gateway_service = GatewayService()
    app.include_router(gateway_router)

    # Add global exception handlers
    common_lib.add_global_exception_handlers(app)

    return app
