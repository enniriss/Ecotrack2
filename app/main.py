import uvicorn
from fastapi import FastAPI
from app.database import init_db, create_ecotrack_from_csv  # ton fichier que tu as partagé
from app.routes import router as routes_router


app = FastAPI()
app.include_router(routes_router)



from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


origins = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# Inclure tes routers si tu en as

# ---- INITIALISATION DB AU LANCEMENT ----
@app.on_event("startup")
def startup_event():
    # Crée les tables et admin
    init_db()
    # Crée/remplit la table Ecotrack à partir du CSV si nécessaire
    create_ecotrack_from_csv()
    print("Database ready.")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
