from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.bicicleta_routes import router as bicicleta_router
from app.routes.erros import registrar_handlers
from app.routes.usuario_routes import router as usuario_router
from app.routes.viagem_routes import router as viagem_router

app = FastAPI(title="Bicicletas Compartilhadas API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

registrar_handlers(app)  # exceções de negócio -> 404 / 409 / 422

app.include_router(bicicleta_router)
app.include_router(usuario_router)
app.include_router(viagem_router)


@app.get("/")
def raiz():
    return {"api": "Bicicletas_Compartilhadas", "docs": "/docs"}