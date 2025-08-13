from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from app.models.database_models import Model

class ModelsManagementService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_models(
        self, 
        limit: int = 50, 
        offset: int = 0, 
        model_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Lấy danh sách models với filter"""
        query = self.db.query(Model)
        
        # Apply filters
        if model_type:
            query = query.filter(Model.model_type == model_type)
        if status:
            query = query.filter(Model.status == status)
        
        # Apply pagination
        models = query.offset(offset).limit(limit).all()
        
        return [
            {
                "id": model.id,
                "name": model.name,
                "description": model.description,
                "params": model.params,
                "model_type": model.model_type,
                "status": model.status,
                "created_at": model.created_at,
                "updated_at": model.updated_at
            }
            for model in models
        ]
    
    def create_model(self, model_data: Dict[str, Any]) -> Dict[str, Any]:
        """Tạo model mới"""
        try:
            # Kiểm tra tên model đã tồn tại
            existing_model = self.db.query(Model).filter(Model.name == model_data["name"]).first()
            if existing_model:
                raise ValueError(f"Model with name '{model_data['name']}' already exists")
            
            # Tạo model mới
            model = Model(
                name=model_data["name"],
                description=model_data.get("description"),
                params=model_data.get("params"),
                model_type=model_data.get("model_type", "XGBoost"),
                status="active"
            )
            
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
            
            return {
                "id": model.id,
                "name": model.name,
                "description": model.description,
                "params": model.params,
                "model_type": model.model_type,
                "status": model.status,
                "created_at": model.created_at,
                "updated_at": model.updated_at
            }
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Failed to create model: {str(e)}")
    
    def get_model_by_id(self, model_id: int) -> Optional[Dict[str, Any]]:
        """Lấy thông tin model theo ID"""
        model = self.db.query(Model).filter(Model.id == model_id).first()
        
        if not model:
            return None
        
        return {
            "id": model.id,
            "name": model.name,
            "description": model.description,
            "params": model.params,
            "model_type": model.model_type,
            "status": model.status,
            "created_at": model.created_at,
            "updated_at": model.updated_at
        }
    
    def update_model(self, model_id: int, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Cập nhật model"""
        model = self.db.query(Model).filter(Model.id == model_id).first()
        
        if not model:
            return None
        
        try:
            # Cập nhật các trường
            for field, value in update_data.items():
                if hasattr(model, field):
                    setattr(model, field, value)
            
            # Cập nhật thời gian
            model.updated_at = datetime.now()
            
            self.db.commit()
            self.db.refresh(model)
            
            return {
                "id": model.id,
                "name": model.name,
                "description": model.description,
                "params": model.params,
                "model_type": model.model_type,
                "status": model.status,
                "created_at": model.created_at,
                "updated_at": model.updated_at
            }
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Failed to update model: {str(e)}")
    
    def delete_model(self, model_id: int) -> bool:
        """Xóa model"""
        model = self.db.query(Model).filter(Model.id == model_id).first()
        
        if not model:
            return False
        
        try:
            # Kiểm tra xem model có được sử dụng trong forecasts không
            if model.forecasts:
                # Nếu có forecasts, chỉ đánh dấu là inactive
                model.status = "inactive"
                model.updated_at = datetime.now()
            else:
                # Nếu không có forecasts, xóa hoàn toàn
                self.db.delete(model)
            
            self.db.commit()
            return True
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Failed to delete model: {str(e)}")

