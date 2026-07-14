# routers/contacts.py
from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy.orm import Session
from database import get_db
import schemas, crud
from sqlalchemy.exc import IntegrityError

router = APIRouter(prefix="/contacts", tags=["Contacts"])

def get_current_user(request: Request, db: Session = Depends(get_db)):
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = crud.get_user_by_session(db, session_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid session")
    return user

@router.post("", response_model=schemas.ContactResponse, status_code=status.HTTP_201_CREATED)
def create_contact(contact_in: schemas.ContactCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    # 카테고리 소유권 선행 검증
    cat = crud.get_category_by_id_and_user(db, contact_in.category_id, current_user.id)
    if not cat:
        raise HTTPException(status_code=422, detail="Invalid category identity")
    try:
        return crud.create_contact(db, contact_in, current_user.id)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Duplicate phone number in your contacts")

@router.get("", response_model=schemas.ContactListResponse)
def list_contacts(
    name: str = Query(None),
    category_id: int = Query(None),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    items = crud.get_contacts_filtered(db, current_user.id, name, category_id)
    return {"total": len(items), "items": items}

@router.patch("/{id}", response_model=schemas.ContactResponse)
def update_contact(id: int, contact_in: schemas.ContactCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    # PRD 지침: 타인의 자원 ID 조작 스캐닝 공격 대비, 무조건 404 처리
    db_contact = crud.get_contact_by_id_and_user(db, id, current_user.id)
    if not db_contact:
        raise HTTPException(status_code=404, detail="Resource not found")
        
    cat = crud.get_category_by_id_and_user(db, contact_in.category_id, current_user.id)
    if not cat:
        raise HTTPException(status_code=422, detail="Invalid category identity")
        
    try:
        updates = contact_in.model_dump(exclude_unset=True)
        return crud.update_contact(db, db_contact, updates)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Duplicate phone number")

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_contact(id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    db_contact = crud.get_contact_by_id_and_user(db, id, current_user.id)
    if not db_contact:
        raise HTTPException(status_code=404, detail="Resource not found")
    crud.delete_contact(db, db_contact)
    return {"message": "Contact deleted successfully"}