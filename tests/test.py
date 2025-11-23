import pytest
import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import sys
import os

# Ajouter le dossier racine du projet au PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.models import Base, User, Ecotrack
from app.database import init_db, _table_exists_and_count, create_ecotrack_from_csv, get_db

# --- Fixtures --- #

@pytest.fixture(scope="function")
def in_memory_db():
    """Crée une base SQLite en mémoire pour chaque test"""
    DATABASE_URL = "sqlite:///:memory:"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)

    yield engine, SessionLocal

    engine.dispose()


# --- Tests --- #

def test_table_exists_and_count_empty(in_memory_db):
    engine, _ = in_memory_db

    # Les tables sont déjà créées par le fixture
    # Inspecter les tables disponibles
    from sqlalchemy import inspect
    inspector = inspect(engine)
    table_names = inspector.get_table_names()
    
    # Chercher "users" au lieu de "user"
    exists = "users" in table_names
    count = None
    if exists:
        with engine.connect() as conn:
            # Utiliser text() pour les requêtes SQL brutes
            res = conn.execute(text("SELECT COUNT(*) FROM users"))
            count = res.scalar()

    assert exists is True, f"Table 'users' non trouvée. Tables disponibles: {table_names}"
    assert count == 0

def test_init_db_adds_admin(in_memory_db):
    engine, SessionLocal = in_memory_db
    
    # Remplacer l'engine dans le module database AVANT d'appeler init_db
    from app import database
    original_engine = database.engine
    original_sessionlocal = database.SessionLocal
    
    database.engine = engine
    database.SessionLocal = SessionLocal

    try:
        init_db()

        db = SessionLocal()
        users = db.query(User).all()
        assert len(users) == 1
        assert users[0].email == "admin@admin.com"
        assert users[0].role == "admin"
        db.close()
    finally:
        # Restaurer les valeurs originales (bonne pratique)
        database.engine = original_engine
        database.SessionLocal = original_sessionlocal
