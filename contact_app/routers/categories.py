# routers/categories.py
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from database import get_db
import schemas, crud, models
from sqlalchemy.exc import IntegrityError

router = APIRouter(prefix="/categories", tags=["Categories"])

def get_current_user(request: Request, db: Session = Depends(get_db)):
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = crud.get_user_by_session(db, session_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid session")
    return user

@router.post("", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(cat_in: schemas.CategoryCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return crud.create_category(db, cat_in, current_user.id)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Category name already exists for this user")

@router.get("", response_model=list[schemas.CategoryResponse])
def list_categories(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_categories_by_user(db, current_user.id)

@router.patch("/{id}", response_model=schemas.CategoryResponse)
def update_category(id: int, cat_in: schemas.CategoryCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    cat = crud.get_category_by_id_and_user(db, id, current_user.id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    try:
        cat.name = cat_in.name
        db.commit()
        db.refresh(cat)
        return cat
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Category name already exists for this user")

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_category(id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    cat = crud.get_category_by_id_and_user(db, id, current_user.id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    contact_count = db.query(models.Contact).filter(
        models.Contact.category_id == id,
        models.Contact.user_id == current_user.id
    ).count()

    if contact_count > 0:
        raise HTTPException(status_code=409, detail=f"Cannot delete category: {contact_count} contact(s) using this category")

    try:
        crud.delete_category(db, id, current_user.id)
        return {"message": "Category deleted"}
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Cannot delete category containing contacts")
