from pydantic import BaseModel, Field
from typing import Optional, Literal


from pydantic import BaseModel, EmailStr

class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str

    class Config:
        orm_mode = True


from pydantic import BaseModel, EmailStr, constr
from typing import Optional

from pydantic import BaseModel, EmailStr, constr

class UserCreate(BaseModel):
    email: EmailStr
    password: str  # mot de passe obligatoire, min 6 caractères

    class Config:
        orm_mode = True



class UserLogin(BaseModel):
    email: EmailStr
    password: str  # même contrainte que pour UserCreate

    class Config:
        orm_mode = True



from pydantic import BaseModel
from typing import Optional

class EcotrackBase(BaseModel):
    date: str
    dep_nb: str
    no2: Optional[float] = None
    o3: Optional[float] = None
    pm10: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    dew_point: Optional[float] = None
    apparent_temperature: Optional[float] = None
    swnow_depth: Optional[float] = None
    snowfall: Optional[float] = None
    rain: Optional[float] = None
    precipitation: Optional[float] = None
    precipitation_probability: Optional[float] = None
    Departement: Optional[str] = None

    class Config:
        orm_mode = True
