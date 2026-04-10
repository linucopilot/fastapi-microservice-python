from fastapi import FastAPI

from api.routes.gateway import router as gateway_router
from services.gateway_service import GatewayService


def create_app() -> FastAPI:
    app = FastAPI(title="API Gateway")
    app.state.gateway_service = GatewayService()
    app.include_router(gateway_router)
    return app
