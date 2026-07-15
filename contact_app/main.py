# main.py
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from database import engine, Base
import models
import routers.auth as auth
import routers.contacts as contacts
import routers.categories as categories
import os

# DB 테이블 자동 생성
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Primal Contacts Management")

# PRD 지침: 500 내부 에러 전면 예외 격리 안전망 구축 규칙 반영
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "시스템 안전망 작동: 내부 처리 중 에러가 발생했습니다."}
    )

# 라우터 등록
app.include_router(auth.router)
app.include_router(contacts.router)
app.include_router(categories.router)

# 프론트엔드 정적 파일 연결
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")