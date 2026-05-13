from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from datetime import datetime
from auth import hash_pw, verify_pw, create_token, decode_token
from database import USERS_DB
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="API com JWT", version="1.0.0")

class RegisterIn(BaseModel):
    username: str
    email: str
    password: str

class UserOut(BaseModel):
    username: str
    email: str
    created_at: str

@app.post("/auth/register", response_model=UserOut, status_code=201, tags=["Auth"])
def register(data: RegisterIn):
    if data.username in USERS_DB:
        raise HTTPException(400, "Usuário já existe")
    USERS_DB[data.username] = {
        "hashed_pw": hash_pw(data.password),
        "email": data.email,
        "created_at": datetime.utcnow().isoformat()
    }
    return UserOut(username=data.username, email=data.email, created_at=USERS_DB[data.username]["created_at"])

@app.post("/auth/login", tags=["Auth"])
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = USERS_DB.get(form.username)
    if not user or not verify_pw(form.password, user["hashed_pw"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais inválidas")
    token = create_token({"sub": form.username})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/me", response_model=UserOut, tags=["Usuário"])
def me(username: str = Depends(decode_token)):
    user = USERS_DB[username]
    return UserOut(username=username, **{k:v for k,v in user.items() if k!="hashed_pw"})

@app.get("/", tags=["Health"])
def root(): return {"status": "ok"}
