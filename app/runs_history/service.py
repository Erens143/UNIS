from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any

from app.models.database_models import ForecastRun, Model, EvaluationMetric

class RunsHistoryService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_runs(
        self, 
        limit: int = 50, 
        offset: int = 0, 
        model_id: Optional[int] = None,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Lấy danh sách forecast runs với filter"""
        query = self.db.query(ForecastRun).join(Model)
        
        # Apply filters
        if model_id:
            query = query.filter(ForecastRun.model_id == model_id)
        if status:
            query = query.filter(ForecastRun.status == status)
        
        # Apply pagination and ordering
        runs = query.order_by(ForecastRun.run_time.desc()).offset(offset).limit(limit).all()
        
        return [
            {
                "id": run.id,
                "model_id": run.model_id,
                "model_name": run.model.name,
                "model_type": run.model.model_type,
                "run_time": run.run_time,
                "status": run.status,
                "execution_time": run.execution_time,
                "records_processed": run.records_processed,
                "notes": run.notes,
                "created_at": run.created_at
            }
            for run in runs
        ]
    
    def get_run_by_id(self, run_id: int) -> Optional[Dict[str, Any]]:
        """Lấy chi tiết forecast run theo ID"""
        run = self.db.query(ForecastRun).join(Model).filter(ForecastRun.id == run_id).first()
        
        if not run:
            return None
        
        # Lấy evaluation metrics
        metrics = self.db.query(EvaluationMetric).filter(
            EvaluationMetric.forecast_run_id == run_id
        ).all()
        
        return {
            "id": run.id,
            "model_id": run.model_id,
            "model_name": run.model.name,
            "model_type": run.model.model_type,
            "run_time": run.run_time,
            "status": run.status,
            "execution_time": run.execution_time,
            "records_processed": run.records_processed,
            "notes": run.notes,
            "created_at": run.created_at,
            "metrics": [
                {
                    "metric_name": m.metric_name,
                    "metric_value": m.metric_value,
                    "created_at": m.created_at
                }
                for m in metrics
            ]
        }
    
    def delete_run(self, run_id: int) -> bool:
        """Xóa forecast run"""
        run = self.db.query(ForecastRun).filter(ForecastRun.id == run_id).first()
        
        if not run:
            return False
        
        try:
            # Xóa evaluation metrics trước
            self.db.query(EvaluationMetric).filter(
                EvaluationMetric.forecast_run_id == run_id
            ).delete()
            
            # Xóa forecast run
            self.db.delete(run)
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Failed to delete run: {str(e)}")

