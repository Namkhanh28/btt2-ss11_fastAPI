from fastapi import FastAPI, Depends, Request, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import models
from database import engine, get_db
from smart_home_plans_service import SmartHomePlansService, SmartHomePlanCreate, response_plan
app = FastAPI()
@app.post("/smart-home-plans", status_code=status.HTTP_201_CREATED)
def create_new_plan(request: Request, payload: SmartHomePlanCreate, db: Session = Depends(get_db)):
    return SmartHomePlansService.create_plan(db, payload, request.url.path)
@app.get("/smart-home-plans")
def get_all_plans(request: Request, db: Session = Depends(get_db)):
    return SmartHomePlansService.get_all_plans(db, request.url.path)
@app.get("/smart-home-plans/{plan_id}")
def get_plan_detail(plan_id: int, request: Request, db: Session = Depends(get_db)):
    return SmartHomePlansService.get_plan_by_id(db, plan_id, request.url.path)
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    error_phrase = "Bad Request"
    if exc.status_code == 404:
        error_phrase = "Not Found"
    elif exc.status_code == 500:
        error_phrase = "Internal Server Error"
    return JSONResponse(
        status_code=exc.status_code,
        content=response_plan(
            status_code=exc.status_code,
            message=exc.detail,
            path=request.url.path,
            error=error_phrase
        )
    )