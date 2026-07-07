from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
import models
class SmartHomePlanCreate(BaseModel):
    plan_code: str
    plan_name: str
    device_quantity: int = Field( gt=0)
    price: float = Field( gt=0)
    @field_validator('plan_name')
    @classmethod
    def plan_name_check(cls, plan: str) -> str:
        if not plan or not plan.strip():
            raise ValueError('khong de trong plan')
        return plan.strip()
def response_plan(status_code: int, message: str, path: str, data: Any = None, error: Any = None):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now().isoformat()
    }
class SmartHomePlansService:
    @staticmethod
    def create_plan(db: Session, plans: SmartHomePlanCreate, path: str):
        smart_plan = models.SmartHomePlan(
            plan_code=plans.plan_code,
            plan_name=plans.plan_name,
            device_quantity=plans.device_quantity,
            price=plans.price
        )
        try:
            db.add(smart_plan)
            db.commit()
            db.refresh(smart_plan)
            new_plan = {
                "id": smart_plan.id,
                "plan_code": smart_plan.plan_code,
                "plan_name": smart_plan.plan_name,
                "device_quantity": smart_plan.device_quantity,
                "price": smart_plan.price
            }
            return response_plan(201, "Thêm gói thiết bị mới thành công", path, data=new_plan)
        except IntegrityError:
            db.rollback() 
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Plan code da ton tai"
            )
        except Exception as err:
            db.rollback() 
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(err)
            )
    @staticmethod
    def get_all_plans(db: Session, path: str):
        plans = db.query(models.SmartHomePlan).all()
        plan_list = []
        for plan in plans:
            new_plan = {
                "id": plan.id,
                "plan_code": plan.plan_code,
                "plan_name": plan.plan_name,
                "device_quantity": plan.device_quantity,
                "price": plan.price
            }
            plan_list.append(new_plan)
        return response_plan(200, "Lấy danh sách thành công", path, data=plan_list)
    @staticmethod
    def get_plan_by_id(db: Session, plan_id: int, path: str) :
        plan = db.query(models.SmartHomePlan).filter(models.SmartHomePlan.id == plan_id).first()
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plan not found"
            )
        planer = {
            "id": plan.id,
            "plan_code": plan.plan_code,
            "plan_name": plan.plan_name,
            "device_quantity": plan.device_quantity,
            "price": plan.price
        }
        return response_plan(200, "Lấy thông tin chi tiết thành công", path, data=planer)