from sqlalchemy.orm import Session
from typing import List, Optional
from app.models import User, Ecotrack


# -------------------- USERS --------------------

def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, email: str, password: str, role: str = "user") -> User:
    user = User(email=email, role=role)
    user.password = password  # utilise le setter pour hasher
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def list_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    return db.query(User).offset(skip).limit(limit).all()


def update_user_role(db: Session, user_id: int, new_role: str) -> Optional[User]:
    user = get_user_by_id(db, user_id)
    if user:
        user.role = new_role
        db.commit()
        db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> bool:
    user = get_user_by_id(db, user_id)
    if user:
        db.delete(user)
        db.commit()
        return True
    return False


# -------------------- ECOTRACK --------------------

def get_ecotrack_by_id(db: Session, ecotrack_id: int) -> Optional[Ecotrack]:
    return db.query(Ecotrack).filter(Ecotrack.id == ecotrack_id).first()


def list_ecotrack(db: Session, skip: int = 0, limit: int = 100) -> List[Ecotrack]:
    return db.query(Ecotrack).offset(skip).limit(limit).all()


def create_ecotrack(db: Session, **kwargs) -> Ecotrack:
    """
    kwargs peut contenir : date, dep_nb, no2, o3, pm10, temperature, humidity, etc.
    """
    record = Ecotrack(**kwargs)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def delete_ecotrack(db: Session, ecotrack_id: int) -> bool:
    record = get_ecotrack_by_id(db, ecotrack_id)
    if record:
        db.delete(record)
        db.commit()
        return True
    return False


def filter_ecotrack_by_dep(db: Session, dep_nb: str) -> List[Ecotrack]:
    return db.query(Ecotrack).filter(Ecotrack.dep_nb == dep_nb).all()


def filter_ecotrack_by_date(db: Session, date: str) -> List[Ecotrack]:
    return db.query(Ecotrack).filter(Ecotrack.date == date).all()
