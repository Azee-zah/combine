import os
import jwt
from fastapi import Security
from fastapi import Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from dotenv import load_dotenv
from datetime import datetime, timedelta


bearer = HTTPBearer()
load_dotenv()

secret_key = os.getenv('secret_key')


def create_token(details:dict, expiry):
    expire = datetime.now() + timedelta(minutes=expiry)

    details.update({"exp" : expire})

    encoded_jwt = jwt.encode(details, secret_key)
    return encoded_jwt

def verify_token(request:HTTPAuthorizationCredentials=Security(bearer)):
    token = request.credentials
    verified_token = jwt.decode(token, secret_key, algorithms=["HS256"])

    expiry_time = verified_token.get("exp")
    return{
        "email": verified_token.get('email'),
        "userId": verified_token.get('userId')
    }


    


