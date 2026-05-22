from fastapi import FastAPI, HTTPException, Body, Path, Query
from typing import Annotated
from pydantic import BaseModel, Field


app = FastAPI()

app.title = "LIBRERIA"

app.version = "1.0"

not_found = {
    404: {
        "description": "Response not found si no se encuentra el id",
        "content": {
            "application/json": {
                "example": {
                    "detail": "Libro no encontrado",
                }
            }
        },
    },
}


INT_ID = Annotated[int, Field(gt=0)]
STR_NOMBRE = Annotated[str, Field(min_length=3)]
INT_PV = Annotated[float, Field(gt=0, lt=999999)]
BOOL_ACTIVO= Annotated[bool, Field(description="Sigue disponible?", deprecated=True)]


class LibroSchema(BaseModel):
    id :INT_ID
    nombre:STR_NOMBRE
    precio:INT_PV
    activo:BOOL_ACTIVO

#No llevan id porque son para los de ruta.
class LibroUpdateSchema(BaseModel):
    nombre:STR_NOMBRE
    precio:INT_PV=15000
    activo:BOOL_ACTIVO=True


libros = [
    {"id":1, "nombre":"Un cuento perfecto", "precio":30000, "activo":True},
    {"id":2, "nombre":"Donde todo brilla", "precio":25000, "activo":True},
    {"id":3, "nombre":"Romper el circulo", "precio":45000, "activo":True},
    {"id":4, "nombre":"El vizconde que me amo", "precio":50000, "activo":True},
    {"id":5, "nombre":"La amiga estupenda", "precio":35000, "activo":True},
    {"id":6, "nombre":"Donde habitan la sirenas", "precio":25000, "activo":True},
    {"id":7, "nombre":"Cuando no queden mas estrellas que contar", "precio":20000, "activo":True},
    {"id":8, "nombre":"Todas esas cosas que te dire mañana", "precio":25000, "activo":True},
    {"id":9, "nombre":"Quedara el amor", "precio":35000, "activo":True},
    {"id":10, "nombre":"Ugly Love", "precio":40000, "activo":True}
]

#MUESTRA TODO EL CONTENIDO DE LA LISTA
@app.get("/libros", response_model=list[LibroSchema])
async def get_libros() ->list[LibroSchema]:
    return libros

#BUSCA POR ID
@app.get("/libros/{id}", response_model=LibroSchema)
async def get_libros_id(id:Annotated[int,Path(gt=0)]):
    for libro in libros:
         if libro ["id"] == id:
            return libro
    raise HTTPException(status_code=404, detail="Libro no encontrado")

#BUSCA POR INICIAL
@app.get("/libros/buscar/inicial", response_model=list[LibroSchema])
async def encontrar_por_inicial (letra: Annotated[str, Query(min_length=1, max_length=1, description="Ingresa una letra")]) -> LibroSchema:
    libro_encontrado = []
    for libro in libros:
        if libro ["nombre"][0].lower() == letra.lower():
            libro_encontrado.append(libro)
    if not libro_encontrado:
        raise HTTPException(status_code=404, detail=f"No hay libro que empiece con la{letra} ")
    else:
        return libro_encontrado


#AGREGA UN NUEVO LIBRO

@app.post("/libros", response_model=list[LibroSchema])
async def publicar_libro(nuevo_libro:LibroSchema):
    libros.append(nuevo_libro.model_dump())
    return libros


#EDITA UN LIBRO
@app.put("/libros/{id}", responses= not_found, response_model=LibroSchema)
async def editar_libro (id:Annotated[int, Path(gt=0, description='Id del art para editar ')], libro_editar:LibroUpdateSchema):
    for libro in libros:
        if libro["id"] == id :
            libro["nombre"] = libro_editar.nombre
            libro["precio"] = libro_editar.precio
            libro["activo"] = libro_editar.activo
            return libro    
    raise HTTPException(status_code=404, detail="Libro no encontrado")


#ELIMINAR UN LIBRO
@app.delete("/libros/{id}", responses=not_found, response_model=list[LibroSchema]) 
async def borra_libro(id: Annotated[int, Path(gt=0)], logico:Annotated[bool, Query (description="True si borrado logico")]):
    for libro in libros:
        if libro["id"] == id:
            if logico:
                libro["activo"] = False
            else:    
                libros.remove(libro)
            return libros
    raise HTTPException(status_code=404, detail="Libro no encontrado")