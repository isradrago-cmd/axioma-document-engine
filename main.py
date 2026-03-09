from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Axioma Document Engine")

class Item(BaseModel):
    id: str
    precio_pagado: float
    peso: float
    cantidad: float

class ProrrateoRequest(BaseModel):
    items: List[Item]
    flete_global: float
    seguro_global: float
    metodo: str = "peso" # peso, valor, cantidad

@app.post("/valoracion/prorrateo")
async def calcular_prorrateo(request: ProrrateoRequest):
    """
    Motor de Valoración: Calcula el Valor Aduana por partida desglosando incrementables.
    Fórmula: Valor Aduana_i = Precio Pagado_i + ( (Peso_i/Peso Total) * Flete Global ) ...
    """
    peso_total = sum(item.peso for item in request.items)
    valor_total = sum(item.precio_pagado for item in request.items)
    cantidad_total = sum(item.cantidad for item in request.items)
    
    resultados = []
    for item in request.items:
        if request.metodo == "peso":
            factor = item.peso / peso_total if peso_total > 0 else 0
        elif request.metodo == "valor":
            factor = item.precio_pagado / valor_total if valor_total > 0 else 0
        else: # cantidad
            factor = item.cantidad / cantidad_total if cantidad_total > 0 else 0
            
        flete_i = factor * request.flete_global
        seguro_i = factor * request.seguro_global
        valor_aduana_i = item.precio_pagado + flete_i + seguro_i
        
        resultados.append({
            "id": item.id,
            "flete_partida": round(flete_i, 4),
            "seguro_partida": round(seguro_i, 4),
            "valor_aduana": round(valor_aduana_i, 4)
        })
        
    return {
        "status": "success",
        "metodo_aplicado": request.metodo,
        "partidas": resultados,
        "suma_total": round(sum(r["valor_aduana"] for r in resultados), 2)
    }

@app.get("/")
async def root():
    return {"service": "axioma-document-engine", "status": "math_engine_online"}
