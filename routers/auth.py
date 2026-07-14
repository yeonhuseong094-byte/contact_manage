# routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from sqlalchemy.orm import Session
from database import get_db
import schemas, crud, security

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_username(db, user_in.username):
        raise HTTPException(status_code=409, detail="Username already exists")
    crud.create_user(db, user_in)
    return {"message": "Signup successful"}

@router.post("/login")
def login(user_in: schemas.UserCreate, response: Response, db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, user_in.username)
    if not user or not security.verify_password(user_in.password, user.password_hash):
        # PRD 지침: 상세 사유 은닉, 401 통합 에러 반환
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    session_id = crud.create_session(db, user.id)
    # 세션 쿠키 설정
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        samesite="lax",
        max_age=3600 # 1시간 예시
    )
    return {"message": "Login successful"}

@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    session_id = request.cookies.get("session_id")
    if session_id:
        crud.delete_session(db, session_id)
    response.delete_cookie("session_id")
    return {"message": "Logout successful"}

@router.get("/me", response_model=schemas.UserResponse)
def get_me(request: Request, db: Session = Depends(get_db)):
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = crud.get_user_by_session(db, session_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid session")
    return user

# 이미지 필수 요소: 현재 실시간 접속 유저 조회 API
@router.get("/active", response_model=list[schemas.UserResponse])
def active_users(db: Session = Depends(get_db)):
    return crud.get_active_users(db)