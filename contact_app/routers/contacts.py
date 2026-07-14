# routers/contacts.py
from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy.orm import Session
from database import get_db
import schemas, models, crud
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

def contact_to_response(contact):
    return {
        "id": contact.id,
        "category_id": contact.category_id,
        "category_name": contact.category.name,
        "name": contact.name,
        "phone": contact.phone,
        "address": contact.address or ""
    }

@router.post("", status_code=status.HTTP_201_CREATED)
def create_contact(contact_in: schemas.ContactCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    cat = crud.get_category_by_id_and_user(db, contact_in.category_id, current_user.id)
    if not cat:
        raise HTTPException(status_code=422, detail="Invalid category identity")
    try:
        db_contact = models.Contact(
            user_id=current_user.id,
            category_id=contact_in.category_id,
            name=contact_in.name,
            phone=contact_in.phone,
            address=contact_in.address
        )
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)
        return contact_to_response(db_contact)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Duplicate phone number in your contacts")

@router.get("")
def list_contacts(
    name: str = Query(None),
    category_id: int = Query(None),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.Contact).filter(models.Contact.user_id == current_user.id)
    if name:
        query = query.filter(models.Contact.name.contains(name))
    if category_id:
        query = query.filter(models.Contact.category_id == category_id)

    contacts = query.all()
    items = [contact_to_response(c) for c in contacts]
    return {"total": len(items), "items": items}

@router.patch("/{id}")
def update_contact(id: int, contact_in: schemas.ContactCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    db_contact = crud.get_contact_by_id_and_user(db, id, current_user.id)
    if not db_contact:
        raise HTTPException(status_code=404, detail="Resource not found")

    cat = crud.get_category_by_id_and_user(db, contact_in.category_id, current_user.id)
    if not cat:
        raise HTTPException(status_code=422, detail="Invalid category identity")

    try:
        db_contact.name = contact_in.name
        db_contact.phone = contact_in.phone
        db_contact.address = contact_in.address
        db_contact.category_id = contact_in.category_id
        db.commit()
        db.refresh(db_contact)
        return contact_to_response(db_contact)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Duplicate phone number")

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_contact(id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    db_contact = crud.get_contact_by_id_and_user(db, id, current_user.id)
    if not db_contact:
        raise HTTPException(status_code=404, detail="Resource not found")
    crud.delete_contact(db, db_contact)
    return {"message": "Contact deleted successfully"}
