from database import db
import os
import uvicorn
from sqlalchemy import text
from fastapi import FastAPI, HTTPException, Depends
from pydantic import Field, BaseModel
from dotenv import load_dotenv
import bcrypt
from middleware import create_token,verify_token
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="Expense App", version="1.0.0")

origins = [
    "http://localhost:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins= origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers= ['*']
)



token_time = int(os.getenv('token_time'))

@app.get('/')
def welcome():
    return{
        'Message' : "Welcome to Helper's Expense Tracker"
    }


class Simple(BaseModel):
    name: str = Field(..., example="Olamide")
    email: str = Field(..., example="olamide@example.com")
    password: str = Field(..., example="ola123")


@app.post('/SignUp')
def SignUp(input: Simple):
    try:
        query = text("""
        SELECT * FROM users
        WHERE email = :email
        """)

        exists = db.execute(query, {"email" : input.email})
        if (exists):
            print("Email already exists")
            # raise HTTPException(status_code=500, detail="Email already exist")
    
        new_query = text("""
            INSERT INTO users(name, email, password)
            VALUES(:name, :email, :password)
        """)

        salt = bcrypt.gensalt()
        hashpassword = bcrypt.hashpw(input.password.encode('utf-8'), salt)
        print(hashpassword)



        db.execute(new_query, {"name": input.name, "email": input.email, "password": hashpassword})
        db.commit()

        return{
            "message" : "Sign up successful",
            "data" : {"name": input.name, "email": input.email}
        }


    except Exception as e :
        raise HTTPException(status_code=500, detail=str(e))
    

class register(BaseModel):
    email: str = Field(..., example="olamide@example.com")
    password: str = Field(..., example="ola123")


@app.post("/Login")
def Log_in(input: register):
    try:

        query = text("""
            SELECT * FROM users
            WHERE email = :email
        """)
        result = db.execute(query, {"email" : input.email}).fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Invalid Email or Password")
        
        verified_password = bcrypt.checkpw(input.password.encode('utf-8'), result.password.encode('utf-8'))

        if not verified_password:
            raise HTTPException(status_code=404, detail="Invalid email or password")
        

        encoded_token = create_token(details={
            "email": result.email,
            "userId": result.id
        }, expiry=token_time)


        return {
            "message": "Logged in successfully",
            "data": encoded_token
        }
    except Exception as e:
        raise HTTPException(status_code=501, detail=str(e))
    

@app.get("/Display_Expense")
def display(expenses=Depends(verify_token)):
    try:
        query = text("""
            SELECT * FROM expense
        """)

        result = db.execute(query)
        expenses = result.fetchall()
        expenses_list = [
            {
                "id": expense.id,
                "description": expense.description,
                "amount": expense.amount,
                "userId": expense.userId
            }
            for expense in expenses
        ]
        return({
            "message": "Successfully fetched",
            "data": expenses_list
        })
    except Exception as e:
        raise HTTPException(status_code=501, detail=str(e))
    

class add(BaseModel):
    description: str=Field(..., example="Lunch")
    amount: int=Field(..., example=2000)

@app.post("/Add to Expense")
def to_add(input:add, user_data= Depends(verify_token)):
    try:
        query = text("""
            INSERT INTO expense(userId, description, amount)
            VALUES(:userId, :description, :amount)
        """)

        db.execute(query, {"userId": user_data["userId"], "description": input.description, "amount": input.amount})
        db.commit()
        return({
            "message": "Successfully added an expense",
            "data": {"userId": user_data["userId"], "description": input.description, "amount": input.amount}
        })
    except Exception as e:
        raise HTTPException(status_code=501, detail=str(e))
    

if __name__ == "__main__":
    uvicorn.run(app, host=os.getenv('host'), port=int(os.getenv('port')))

    
   

