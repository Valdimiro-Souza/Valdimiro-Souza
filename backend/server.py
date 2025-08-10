from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Colaborador(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    cargo: Optional[str] = None
    setor: Optional[str] = None
    criado_em: datetime = Field(default_factory=datetime.utcnow)

class ColaboradorCreate(BaseModel):
    nome: str
    cargo: Optional[str] = None
    setor: Optional[str] = None

class RAC(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    colaborador_id: str
    categoria: str  # RAC 01, RAC 02, etc.
    tipo: str  # Nome do treinamento/procedimento
    codigo: str  # PRO-XXXXX, NR-XX
    data_vencimento: datetime
    status: str  # 'válido', 'vencendo', 'vencido'
    observacoes: Optional[str] = None
    criado_em: datetime = Field(default_factory=datetime.utcnow)

class RACCreate(BaseModel):
    colaborador_id: str
    categoria: str
    tipo: str
    codigo: str
    data_vencimento: datetime
    observacoes: Optional[str] = None

class RACUpdate(BaseModel):
    categoria: Optional[str] = None
    tipo: Optional[str] = None
    codigo: Optional[str] = None
    data_vencimento: Optional[datetime] = None
    observacoes: Optional[str] = None

# Helper function to calculate RAC status
def calcular_status_rac(data_vencimento: datetime) -> str:
    hoje = datetime.utcnow()
    diferenca = (data_vencimento - hoje).days
    
    if diferenca < 0:
        return 'vencido'
    elif diferenca <= 30:
        return 'vencendo'
    else:
        return 'valido'

# Colaboradores endpoints
@api_router.post("/colaboradores", response_model=Colaborador)
async def criar_colaborador(colaborador: ColaboradorCreate):
    colaborador_dict = colaborador.dict()
    colaborador_obj = Colaborador(**colaborador_dict)
    await db.colaboradores.insert_one(colaborador_obj.dict())
    return colaborador_obj

@api_router.get("/colaboradores", response_model=List[Colaborador])
async def listar_colaboradores():
    colaboradores = await db.colaboradores.find().to_list(1000)
    return [Colaborador(**colaborador) for colaborador in colaboradores]

@api_router.get("/colaboradores/{colaborador_id}", response_model=Colaborador)
async def obter_colaborador(colaborador_id: str):
    colaborador = await db.colaboradores.find_one({"id": colaborador_id})
    if not colaborador:
        raise HTTPException(status_code=404, detail="Colaborador não encontrado")
    return Colaborador(**colaborador)

@api_router.delete("/colaboradores/{colaborador_id}")
async def deletar_colaborador(colaborador_id: str):
    # Primeiro, deletar todos os RACs do colaborador
    await db.racs.delete_many({"colaborador_id": colaborador_id})
    # Depois, deletar o colaborador
    resultado = await db.colaboradores.delete_one({"id": colaborador_id})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Colaborador não encontrado")
    return {"message": "Colaborador deletado com sucesso"}

# RACs endpoints
@api_router.post("/racs", response_model=RAC)
async def criar_rac(rac: RACCreate):
    # Verificar se o colaborador existe
    colaborador = await db.colaboradores.find_one({"id": rac.colaborador_id})
    if not colaborador:
        raise HTTPException(status_code=404, detail="Colaborador não encontrado")
    
    rac_dict = rac.dict()
    status = calcular_status_rac(rac.data_vencimento)
    rac_obj = RAC(**rac_dict, status=status)
    await db.racs.insert_one(rac_obj.dict())
    return rac_obj

@api_router.get("/racs", response_model=List[RAC])
async def listar_racs():
    racs = await db.racs.find().to_list(1000)
    # Atualizar status de cada RAC
    for rac in racs:
        rac['status'] = calcular_status_rac(rac['data_vencimento'])
    return [RAC(**rac) for rac in racs]

@api_router.get("/racs/colaborador/{colaborador_id}", response_model=List[RAC])
async def listar_racs_por_colaborador(colaborador_id: str):
    racs = await db.racs.find({"colaborador_id": colaborador_id}).to_list(1000)
    # Atualizar status de cada RAC
    for rac in racs:
        rac['status'] = calcular_status_rac(rac['data_vencimento'])
    return [RAC(**rac) for rac in racs]

@api_router.put("/racs/{rac_id}", response_model=RAC)
async def atualizar_rac(rac_id: str, rac_update: RACUpdate):
    rac_atual = await db.racs.find_one({"id": rac_id})
    if not rac_atual:
        raise HTTPException(status_code=404, detail="RAC não encontrado")
    
    update_dict = {k: v for k, v in rac_update.dict().items() if v is not None}
    
    # Se a data de vencimento foi atualizada, recalcular o status
    if 'data_vencimento' in update_dict:
        update_dict['status'] = calcular_status_rac(update_dict['data_vencimento'])
    else:
        update_dict['status'] = calcular_status_rac(rac_atual['data_vencimento'])
    
    await db.racs.update_one({"id": rac_id}, {"$set": update_dict})
    
    rac_atualizado = await db.racs.find_one({"id": rac_id})
    return RAC(**rac_atualizado)

@api_router.delete("/racs/{rac_id}")
async def deletar_rac(rac_id: str):
    resultado = await db.racs.delete_one({"id": rac_id})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="RAC não encontrado")
    return {"message": "RAC deletado com sucesso"}

# Dashboard endpoint
@api_router.get("/dashboard")
async def obter_dashboard():
    # Contar colaboradores
    total_colaboradores = await db.colaboradores.count_documents({})
    
    # Buscar todos os RACs
    racs = await db.racs.find().to_list(1000)
    
    # Calcular estatísticas
    total_racs = len(racs)
    racs_validos = 0
    racs_vencendo = 0
    racs_vencidos = 0
    
    for rac in racs:
        status = calcular_status_rac(rac['data_vencimento'])
        if status == 'valido':
            racs_validos += 1
        elif status == 'vencendo':
            racs_vencendo += 1
        elif status == 'vencido':
            racs_vencidos += 1
    
    # RACs vencendo nos próximos 7 dias
    hoje = datetime.utcnow()
    proximos_7_dias = hoje + timedelta(days=7)
    
    racs_proximos = []
    for rac in racs:
        if hoje <= rac['data_vencimento'] <= proximos_7_dias:
            colaborador = await db.colaboradores.find_one({"id": rac['colaborador_id']})
            racs_proximos.append({
                **rac,
                'colaborador_nome': colaborador['nome'] if colaborador else 'Desconhecido'
            })
    
    return {
        "total_colaboradores": total_colaboradores,
        "total_racs": total_racs,
        "racs_validos": racs_validos,
        "racs_vencendo": racs_vencendo,
        "racs_vencidos": racs_vencidos,
        "racs_proximos_7_dias": racs_proximos
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()