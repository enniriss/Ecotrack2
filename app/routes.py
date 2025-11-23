from fastapi import APIRouter, Depends, HTTPException, status 
from sqlalchemy.orm import Session 
from datetime import datetime, timedelta 
import os 
from jose import jwt 
from jose.exceptions import JWTError, ExpiredSignatureError 
from pydantic import EmailStr 
from app import database, models, schema 
from app.database import get_db 
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm 
from sqlalchemy.exc import IntegrityError 

router = APIRouter() 
SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret") 
ALGORITHM = "HS256" 
ACCESS_TOKEN_EXPIRE_MINUTES = 200 
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token") 

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
    
def get_user_by_email(db: Session, email: str): 
    return db.query(models.User).filter(models.User.email == email).first()

def authenticate_user(db: Session, email: str, password: str): 
    user = get_user_by_email(db, email) 
    if not user: 
        return None 
    if not user.check_password(password): 
        return None 
    return user

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)): 
    credentials_exception = HTTPException( status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"}, )
    try: 
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub") 
        role: str | None = payload.get("role")
        if email is None or role is None: 
            raise credentials_exception
    except ExpiredSignatureError: 
        raise HTTPException( status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired", headers={"WWW-Authenticate": "Bearer"}, ) 
    except JWTError: raise credentials_exception

    user = get_user_by_email(db, email=email) 
    if user is None: 
        raise credentials_exception
    
    user.role = role
    return user



def require_role(*roles): 
    def role_checker(current_user: models.User = Depends(get_current_user)): 
        if current_user.role not in roles: 
            raise HTTPException( status_code=403, detail="Accès refusé : rôle insuffisant" ) 
        return current_user 
    return role_checker



@router.post("/register", response_model=schema.UserOut)
def register(user_in: schema.UserCreate, db: Session = Depends(get_db)): 
    user = models.User(email=user_in.email) 
    user.password = user_in.password 
    db.add(user) 
    try: 
        db.commit()
    except IntegrityError: 
        db.rollback() 
        raise HTTPException(status_code=400, detail="Email already registered") 
    return user

@router.post("/token") 
def login_for_access_token(form_data: schema.UserLogin, db: Session = Depends(get_db)): 
    user = authenticate_user(db, form_data.email, form_data.password) 
    if not user: 
        raise HTTPException( status_code=status.HTTP_401_UNAUTHORIZED, detail="Email ou mot de passe incorrect", headers={"WWW-Authenticate": "Bearer"}, )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES) 
    access_token = create_access_token(data={"sub": user.email, "role": user.role}, expires_delta=access_token_expires )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schema.UserOut)
def read_me(current_user: models.User = Depends(get_current_user)): 
    return current_user




@router.get("/ecotrack_deadline", response_model=list[schema.EcotrackBase])
def get_ecotrack_by_deadline(
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retourne les écotracks dont la date est comprise entre start_date et end_date.
    Format attendu : YYYY-MM-DD
    """
    # Vérification des formats
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Les dates doivent être au format YYYY-MM-DD"
        )

    if start > end:
        raise HTTPException(
            status_code=400,
            detail="start_date doit être antérieure ou égale à end_date"
        )

    results = (
        db.query(models.Ecotrack)
        .filter(models.Ecotrack.date >= start.strftime("%Y-%m-%d"))
        .filter(models.Ecotrack.date <= end.strftime("%Y-%m-%d"))
        .all()
    )
    return results


@router.post(
    "/ecotrack_data",
    response_model=schema.EcotrackBase,
    dependencies=[Depends(require_role("admin"))]
)
def create_ecotrack_entry(
    entry_in: schema.EcotrackBase,
    db: Session = Depends(get_db)
):
    entry = models.Ecotrack(**entry_in.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put(
    "/ecotrack_data/{entry_id}",
    response_model=schema.EcotrackBase,
    dependencies=[Depends(require_role("admin"))]
)
def update_ecotrack_entry(
    entry_id: int,
    entry_in: schema.EcotrackBase,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    entry = db.query(models.Ecotrack).get(entry_id)
    if not entry:
        raise HTTPException(404, "Entry not found")

    for key, value in entry_in.model_dump().items():
        setattr(entry, key, value)

    db.commit()
    db.refresh(entry)
    return entry


@router.delete(
    "/ecotrack_data/{entry_id}",
    dependencies=[Depends(require_role("admin"))]
)
def delete_ecotrack_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(models.Ecotrack).get(entry_id)
    if not entry:
        raise HTTPException(404, "Entry not found")

    db.delete(entry)
    db.commit()
    return {"message": "Entry deleted successfully"}



@router.get("/ecotrack/summarize", response_model=list[schema.EcotrackBase])
def summarize_ecotrack_data(
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    by_department: bool = True,
    method: str = "avg"  # "avg" ou "sum"
):
    """
    Retourne un résumé des données Ecotrack, par exemple la moyenne ou la somme
    des polluants, éventuellement par département.
    """

    # Validation rapide
    if method not in ("avg", "sum"):
        raise HTTPException(status_code=400, detail="method must be 'avg' or 'sum'")

    query = db.query(models.Ecotrack)

    if start_date:
        query = query.filter(models.Ecotrack.date >= start_date)
    if end_date:
        query = query.filter(models.Ecotrack.date <= end_date)

    from sqlalchemy import func

    # Sélecteur de fonction : avg ou sum
    agg_func = func.sum if method == "sum" else func.avg

    if by_department:
        results = (
            query
            .with_entities(
                models.Ecotrack.dep_nb,
                models.Ecotrack.Departement,
                agg_func(models.Ecotrack.no2).label("value_no2"),
                agg_func(models.Ecotrack.o3).label("value_o3"),
                agg_func(models.Ecotrack.pm10).label("value_pm10"),
                agg_func(models.Ecotrack.temperature).label("value_temperature"),
                agg_func(models.Ecotrack.humidity).label("value_humidity"),
                agg_func(models.Ecotrack.dew_point).label("value_dew_point"),
                agg_func(models.Ecotrack.apparent_temperature).label("value_apparent_temperature"),
                agg_func(models.Ecotrack.swnow_depth).label("value_swnow_depth"),
                agg_func(models.Ecotrack.snowfall).label("value_snowfall"),
                agg_func(models.Ecotrack.rain).label("value_rain"),
                agg_func(models.Ecotrack.precipitation).label("value_precipitation"),
            )
            .group_by(models.Ecotrack.dep_nb)
            .all()
        )
    else:
        results = (
            query
            .with_entities(
                models.Ecotrack.dep_nb,
                models.Ecotrack.Departement,
                agg_func(models.Ecotrack.no2).label("value_no2"),
                agg_func(models.Ecotrack.o3).label("value_o3"),
                agg_func(models.Ecotrack.pm10).label("value_pm10"),
                agg_func(models.Ecotrack.temperature).label("value_temperature"),
                agg_func(models.Ecotrack.humidity).label("value_humidity"),
                agg_func(models.Ecotrack.dew_point).label("value_dew_point"),
                agg_func(models.Ecotrack.apparent_temperature).label("value_apparent_temperature"),
                agg_func(models.Ecotrack.swnow_depth).label("value_swnow_depth"),
                agg_func(models.Ecotrack.snowfall).label("value_snowfall"),
                agg_func(models.Ecotrack.rain).label("value_rain"),
                agg_func(models.Ecotrack.precipitation).label("value_precipitation"),
            )
            .all()
        )

    # Convertir les résultats
    summary = []
    for row in results:
        summary.append(
    schema.EcotrackBase(
        date="N/A",
        dep_nb=getattr(row, "dep_nb", "N/A"),
        no2=row.value_no2,
        o3=row.value_o3,
        pm10=row.value_pm10,
        temperature=row.value_temperature,
        humidity=row.value_humidity,
        dew_point=row.value_dew_point,
        apparent_temperature=row.value_apparent_temperature,
        swnow_depth=row.value_swnow_depth,
        snowfall=row.value_snowfall,
        rain=row.value_rain,
        precipitation=row.value_precipitation)
)

    return summary



@router.get("/most_polluted", response_model=dict)
def get_most_polluted_days(
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retourne le jour le plus pollué pour chaque polluant (NO2, O3, PM10)
    dans la période donnée.
    Format demandé :
    {
        "max_no2": {...},
        "max_o3": {...},
        "max_pm10": {...}
    }
    """

    from sqlalchemy import func

    # Requête de base
    base_query = db.query(models.Ecotrack)

    if start_date:
        base_query = base_query.filter(models.Ecotrack.date >= start_date)
    if end_date:
        base_query = base_query.filter(models.Ecotrack.date <= end_date)

    pollutants = {
        "max_no2": "no2",
        "max_o3": "o3",
        "max_pm10": "pm10"
    }

    response = {}

    for key, pollutant in pollutants.items():

        # Trouver la valeur maximale
        max_value = (
            base_query
            .with_entities(func.max(getattr(models.Ecotrack, pollutant)))
            .scalar()
        )

        if max_value is None:
            response[key] = None
            continue

        # Récupérer la ligne correspondant à cette valeur
        max_row = (
            base_query
            .filter(getattr(models.Ecotrack, pollutant) == max_value)
            .order_by(models.Ecotrack.dep_nb.asc())  # ou date.asc()
            .first()
        )

        print("max_row : ", max_row.dep_nb, "key", key)

        if max_row:
            response[key] = {
                "dep_nb": max_row.dep_nb,
                "Departement": max_row.Departement,  # ← vérifie que ton modèle contient bien dep_name
                "date": max_row.date,
                pollutant: max_value
            }

    return response






@router.get("/less_polluted", response_model=dict)
def get_less_polluted_days(
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    from sqlalchemy import func

    # Requête de base
    base_query = db.query(models.Ecotrack)

    if start_date:
        base_query = base_query.filter(models.Ecotrack.date >= start_date)
    if end_date:
        base_query = base_query.filter(models.Ecotrack.date <= end_date)

    pollutants = {
        "min_no2": "no2",
        "min_o3": "o3",
        "min_pm10": "pm10"
    }

    response = {}

    for key, pollutant in pollutants.items():

        # Trouver la valeur maximale
        min_value = (
            base_query
            .with_entities(func.min(getattr(models.Ecotrack, pollutant)))
            .scalar()
        )

        if min_value is None:
            response[key] = None
            continue

        # Récupérer la ligne correspondant à cette valeur
        
        min_row = (
            base_query
            .filter(getattr(models.Ecotrack, pollutant) == min_value)
            .order_by(models.Ecotrack.dep_nb.asc()) 
            .first()
        )


        if min_row:
            response[key] = {
                "dep_nb": min_row.dep_nb,
                "Departement": min_row.Departement, 
                "date": min_row.date,
                pollutant: min_value
            }

    return response
