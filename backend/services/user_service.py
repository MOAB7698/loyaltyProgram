from sqlalchemy.orm import Session
from models.user import User, Role, Permission
from schemas.user_schemas import UserCreate, UserUpdate
from services.auth_service import get_password_hash
from typing import List

def get_user_by_email(db: Session, email: str) -> User:
    return db.query(User).filter(User.email == email).first()

def get_user_by_id(db: Session, user_id: int) -> User:
    return db.query(User).filter(User.id == user_id).first()

def create_user(db: Session, user: UserCreate) -> User:
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password,
        is_active=user.is_active,
        role_id=user.role_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: UserUpdate) -> User:
    db_user = get_user_by_id(db, user_id)
    if db_user:
        for key, value in user_update.dict(exclude_unset=True).items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int) -> bool:
    db_user = get_user_by_id(db, user_id)
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False

def get_roles(db: Session) -> List[Role]:
    return db.query(Role).all()

def get_permissions(db: Session) -> List[Permission]:
    return db.query(Permission).all()

def check_user_permission(db: Session, user_id: int, permission_name: str) -> bool:
    user = get_user_by_id(db, user_id)
    if user:
        permissions = [p.name for p in user.role.permissions]
        return permission_name in permissions
    return False