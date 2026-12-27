import os
import jwt
from time import time
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

load_dotenv()

SECRET = os.getenv("JWT_SECRET")
PASSWORD = os.getenv("ADMIN_PASSWORD")
oauth2 = OAuth2PasswordBearer(tokenUrl="login")

# создание токена
def create_token(username):
    data = {"sub": username, "exp": int(time()) + 1800}
    return jwt.encode(data, SECRET, algorithm="HS256")

# проверка токена 
def check_token(token: str = Depends(oauth2)):
    try:
        data = jwt.decode(token, SECRET, algorithms=["HS256"], options={"require": ["sub", "exp"]})
        return data["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Недействительный токен")