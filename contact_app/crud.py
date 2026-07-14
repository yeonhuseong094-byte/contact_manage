# crud.py
from sqlalchemy.orm import Session
import models, schemas, security

# --- Auth ---
def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user_in: schemas.UserCreate):
    hashed = security.hash_password(user_in.password)
    db_user = models.User(username=user_in.username, password_hash=hashed)
    db.add(db_user)
    db.flush() # ID 발급을 위해 트랜잭션 도중 반영
    
    # 기본 카테고리 3종 시딩 (동일 트랜잭션)
    default_categories = ["가족", "친구", "기타"]
    for cat_name in default_categories:
        db_cat = models.Category(user_id=db_user.id, name=cat_name)
        db.add(db_cat)
        
    db.commit()
    db.refresh(db_user)
    return db_user

def create_session(db: Session, user_id: int) -> str:
    session_id = security.generate_session_id()
    db_session = models.Session(session_id=session_id, user_id=user_id)
    db.add(db_session)
    db.commit()
    return session_id

def get_user_by_session(db: Session, session_id: str):
    db_session = db.query(models.Session).filter(models.Session.session_id == session_id).first()
    if db_session:
        return db_session.user
    return None

def delete_session(db: Session, session_id: str):
    db_session = db.query(models.Session).filter(models.Session.session_id == session_id).first()
    if db_session:
        db.delete(db_session)
        db.commit()
        return True
    return False

# 이미지 요구사항: 현재 접속자 목록 조회
def get_active_users(db: Session):
    return db.query(models.User).join(models.Session).distinct().all()

# --- Categories ---
def get_categories_by_user(db: Session, user_id: int):
    return db.query(models.Category).filter(models.Category.user_id == user_id).all()

def get_category_by_id_and_user(db: Session, cat_id: int, user_id: int):
    return db.query(models.Category).filter(models.Category.id == cat_id, models.Category.user_id == user_id).first()

def create_category(db: Session, cat_in: schemas.CategoryCreate, user_id: int):
    db_cat = models.Category(user_id=user_id, name=cat_in.name)
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat

def delete_category(db: Session, cat_id: int, user_id: int) -> bool:
    db_cat = get_category_by_id_and_user(db, cat_id, user_id)
    if db_cat:
        db.delete(db_cat)
        db.commit()
        return True
    return False

# --- Contacts ---
def create_contact(db: Session, contact_in: schemas.ContactCreate, user_id: int):
    db_contact = models.Contact(
        user_id=user_id,
        category_id=contact_in.category_id,
        name=contact_in.name,
        phone=contact_in.phone,
        address=contact_in.address
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return schemas.ContactResponse(
        id=db_contact.id,
        category_id=db_contact.category_id,
        category_name=db_contact.category.name,
        name=db_contact.name,
        phone=db_contact.phone,
        address=db_contact.address or ""
    )

def get_contacts_filtered(db: Session, user_id: int, name: str = None, category_id: int = None):
    query = db.query(models.Contact).filter(models.Contact.user_id == user_id)
    if name:
        query = query.filter(models.Contact.name.contains(name))
    if category_id:
        query = query.filter(models.Contact.category_id == category_id)

    contacts = query.all()
    results = []
    for c in contacts:
        results.append(schemas.ContactResponse(
            id=c.id,
            category_id=c.category_id,
            category_name=c.category.name,
            name=c.name,
            phone=c.phone,
            address=c.address or ""
        ))
    return results

def get_contact_by_id_and_user(db: Session, contact_id: int, user_id: int):
    return db.query(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == user_id).first()

def update_contact(db: Session, db_contact: models.Contact, updates: dict):
    for key, value in updates.items():
        setattr(db_contact, key, value)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def delete_contact(db: Session, db_contact: models.Contact):
    db.delete(db_contact)
    db.commit()