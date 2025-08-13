from fastapi import APIRouter
from app.data_ingestion.controller import router as data_router
from app.models_forecasting.controller import router as models_router
from app.evaluation.controller import router as evaluation_router
from app.history.controller import router as history_router
from app.system.controller import router as system_router
from app.models_management.controller import router as models_mgmt_router
from app.forecasting.controller import router as forecasting_router
from app.runs_history.controller import router as runs_history_router

api_router = APIRouter()

# Include tất cả các routers
api_router.include_router(data_router)
api_router.include_router(models_router)
api_router.include_router(evaluation_router)
api_router.include_router(history_router)
api_router.include_router(system_router)
api_router.include_router(models_mgmt_router)
api_router.include_router(forecasting_router)
api_router.include_router(runs_history_router)
