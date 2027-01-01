from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from database import engine
from routers import categories, products, movements, auth

app = FastAPI(title="inventario")
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(movements.router)
app.include_router(auth.router)

@app.get("/")
def root():
    return {"mensaje":"Api funcionando"}

@app.get("/db")
def check_db():
    try:
        with engine.connect() as connection:
            db_name = connection.execute(text("SELECT DATABASE()")).scalar()
            return {"conexion:":"ok","base de datos":db_name}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=503, detail="no se pudo conectar a la base de datos")

