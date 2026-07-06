from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from pydantic import BaseModel

# Create FastAPI app
app = FastAPI()

# Custom CORS Middleware
@app.middleware("http")
async def cors_middleware(request: Request, call_next):
    origin = request.headers.get("origin")
    
    # Handle preflight OPTIONS requests
    if request.method == "OPTIONS":
        response = JSONResponse(status_code=200, content={})
        response.headers["Access-Control-Allow-Origin"] = origin or "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response
    
    # Handle all other requests
    response = await call_next(request)
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
    else:
        response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    return response

# Password Hashing
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# In-memory "database"
users_db = {}

# Pydantic models
class User(BaseModel):
    name: str
    email: str
    password: str

class Login(BaseModel):
    email: str
    password: str

# Home API
@app.get("/")
def home():
    return {
        "message": "Student Management API Running Successfully"
    }


# Register API
@app.post("/register")
def register(user: User):
    if user.email in users_db:
        return {
            "message": "Email already exists"
        }

    hashed_password = pwd_context.hash(user.password)
    users_db[user.email] = {
        "name": user.name,
        "email": user.email,
        "password": hashed_password
    }

    return {
        "message": "Registration Successful"
    }


# Login API
@app.post("/login")
def login(login_data: Login):
    user = users_db.get(login_data.email)
    if not user:
        return {
            "message": "User not found"
        }

    if pwd_context.verify(login_data.password, user["password"]):
        return {
            "message": "Login Successful",
            "name": user["name"]
        }

    return {
        "message": "Invalid Password"
    }