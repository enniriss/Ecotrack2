import os
import pandas as pd
from sqlalchemy import inspect, text, create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, User, Ecotrack

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ecotrack.db")
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def _table_exists_and_count(table_name: str):
    """Retourne (exists: bool, count: int|None)."""
    engine.dispose()  # s'assure d'une connexion fraîche
    inspector = inspect(engine)
    exists = table_name in inspector.get_table_names()
    count = None
    if exists:
        with engine.connect() as conn:
            try:
                res = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                count = res.scalar()
            except Exception:
                count = None
    return exists, count


def init_db():
    """
    Crée les tables manquantes. Ajoute un admin si la table 'user' est nouvelle ou vide.
    """
    # debug rapide
    print("Using DB:", engine.url)

    # inspect avant create_all pour savoir si la table existait
    engine.dispose()
    inspector = inspect(engine)
    tables_before = set(inspector.get_table_names())

    # crée toutes les tables manquantes
    Base.metadata.create_all(bind=engine)

    # réinspecte
    inspector = inspect(engine)
    tables_after = set(inspector.get_table_names())

    user_table = User.__tablename__

    existed_before = user_table in tables_before
    exists_after = user_table in tables_after

    if not exists_after:
        print(f"Table '{user_table}' absente après create_all() — vérifier Base/models.")
        return

    # si la table n'existait pas avant -> on veut ajouter l'admin
    if not existed_before:
        should_add_admin = True
        reason = "table nouvellement créée"
    else:
        # si elle existait déjà mais est vide -> on peut aussi insérer l'admin
        _, cnt = _table_exists_and_count(user_table)
        should_add_admin = (cnt == 0)
        reason = f"table existait déjà (cnt={cnt})"

    if should_add_admin:
        print(f"Ajout d'un admin car {reason}.")
        db = SessionLocal()
        try:
            admin = User(email="admin@admin.com", role="admin")
            admin.password = "admin"
            db.add(admin)
            db.commit()
            print("Admin ajouté : admin@admin.com / admin")
        except Exception as e:
            db.rollback()
            print("Erreur lors de la création de l'admin :", e)
        finally:
            db.close()
    else:
        print(f"Pas d'ajout d'admin — {reason}.")


def get_db(): 
    """ Générateur qui fournit une session SQLAlchemy et la ferme automatiquement. Usage (FastAPI dependency ou manuel): db = next(get_db()) with next(get_db()) as db: ... """ 
    db = SessionLocal() 
    try: 
        yield db 
    finally: 
        db.close()


def create_ecotrack_from_csv():
    """
    Crée la table Ecotrack si manquante, et insère les données si la table est vide.
    """
    table_name = Ecotrack.__tablename__
    print("Using DB:", engine.url)

    existed, count = _table_exists_and_count(table_name)
    print(f"État avant create_all: existed={existed}, count={count}")

    # crée les tables manquantes
    Base.metadata.create_all(engine)

    # ré-évaluer état après création
    existed_after, count_after = _table_exists_and_count(table_name)
    print(f"État après create_all: existed={existed_after}, count={count_after}")

    # Si la table existe et contient déjà des lignes -> rien à faire
    if existed_after and (count_after and count_after > 0):
        print(f"Table '{table_name}' existe et contient {count_after} lignes → aucune insertion.")
        return

    # Charger et merger les CSV
    data_pollution = pd.read_csv("./my_data/data_pollution.csv")
    data_meteo = pd.read_csv("./my_data/data_meteo.csv")

    data = data_pollution.merge(
        data_meteo,
        left_on=["date", "dep_nb"],
        right_on=["time", "dep_nb"],
        how="inner"
    ).drop(columns=["time"], errors="ignore")

    if data.empty:
        print("Aucune donnée à insérer (fichiers CSV vides ou merge produit rien).")
        return

    # Insérer (append) — si la table venait d'être créée ou était vide cela remplira
    data.to_sql(table_name, con=engine, if_exists="append", index=False)
    print(f"Table '{table_name}' remplie avec {len(data)} lignes.")
