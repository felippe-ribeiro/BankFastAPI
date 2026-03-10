from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel

class DepositoRequest(BaseModel):
    valor: float

app = FastAPI()

SECRET_KEY="Niuef*&¨%Q*&RF#bbs879f"
ALGORITHM = "HS256"

security = HTTPBearer()

#Fake DataBase

usuarios = {
    "felippe": {
        "senha": "123",
        "saldo": 1000,
        "limite": 500,
        "extrato": []
    }
}

#Gerar Token
def criar_token(username: str):
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=2)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

#Validar Token
def validar_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
    except:
        raise HTTPException(status_code=401, detail="Token inválido")
    
    if username not in usuarios:
        raise HTTPException(status_code=401, detail="Usuário inválido")
    
    return username

#Login

@app.post("/login")
def login(username: str, senha: str):
    user = usuarios.get(username)

    if not user or user["senha"] != senha:
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    
    token = criar_token(username)

    return {
        "access_token": token,
        "token_type": "bearer"
    }

#Saldo
@app.get("/saldo")
def saldo(username: str = Depends(validar_token)):

    return {
        "saldo": usuarios[username]["saldo"],
        "limite": usuarios[username]["limite"]
    }

#Deposito 
@app.post("/deposito")
def deposito(valor: float, username: str = Depends(validar_token)):
    conta = usuarios[username]
    if valor > 0:
        conta["saldo"] += valor

        conta["extrato"].append({
            "tipo": "deposito",
            "valor": valor,
            "data": datetime.now()
        })
        
        return {
            "mensagem": "Deposito realizado",
            "saldo_atual": conta["saldo"]
        }
    else:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que 0 (zero)")
    
@app.post("/deposito2")
def deposito(dados: DepositoRequest, username: str = Depends(validar_token)):

    conta = usuarios[username]

    conta["saldo"] += dados.valor

    conta["extrato"].append({
        "tipo": "deposito",
        "valor": dados.valor,
        "data": datetime.now(timezone.utc)
    })

    return {
        "mensagem": "Depósito realizado com sucesso",
        "saldo_atual": conta["saldo"]
    }

#saque/
@app.post("/saque")
def saque(valor: float, username: str = Depends(validar_token)):

    conta = usuarios[username]

    saldo_total = conta["saldo"] + conta["limite"]

    if valor > saldo_total:
        raise HTTPException(status_code=400, detail="Saldo insuficiente")
    
    conta["saldo"] -= valor

    conta["extrato"].append({
        "tipo": "saque",
        "valor": valor,
        "data": datetime.now()
    })

    return {
        "mensagem": "Saque realizado",
        "saldo_atual": conta["saldo"]
    }

#Extrato
@app.get("/extrato")
def extrato(username: str = Depends(validar_token)):

    return {
        "extrato": usuarios[username]["extrato"]
    }