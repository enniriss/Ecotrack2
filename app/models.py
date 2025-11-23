from sqlalchemy import Column, Integer, String, Float, CheckConstraint, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
import bcrypt

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, unique=True, nullable=False)
    _password = Column(String, nullable=False)
    role = Column(String, default='user')

    __table_args__ = (
        UniqueConstraint('email', name='uix_email'),
        CheckConstraint("role IN ('user', 'admin')", name="check_role_allowed"),
    )

    @property
    def password(self):
        raise AttributeError("Password is write-only")

    @password.setter
    def password(self, plaintext):
        if plaintext is None:
            raise ValueError("Password cannot be None")
        hashed = bcrypt.hashpw(plaintext.encode('utf-8'), bcrypt.gensalt())
        self._password = hashed.decode('utf-8')

    def check_password(self, plaintext):
        stored = getattr(self, '_password', None)
        if not stored:
            return False
        return bcrypt.checkpw(plaintext.encode('utf-8'), stored.encode('utf-8'))


class Ecotrack(Base):
    __tablename__ = 'ecotrack'

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String, nullable=False)
    dep_nb = Column(String, nullable=False)
    no2 = Column(Float, nullable=True)
    o3 = Column(Float, nullable=True)
    pm10 = Column(Float, nullable=True)
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    dew_point = Column(Float, nullable=True)
    apparent_temperature = Column(Float, nullable=True)
    swnow_depth = Column(Float, nullable=True)
    snowfall = Column(Float, nullable=True)
    rain = Column(Float, nullable=True)
    precipitation = Column(Float, nullable=True)
    precipitation_probability = Column(Float, nullable=True)
    Departement = Column(String, nullable=True)
