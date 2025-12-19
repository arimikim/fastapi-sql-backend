# FAstApi with sql integration 


#CRUD OPERATION / HTTP requests
 
 #create - POST
    #read - GET
    #update - PUT
    #delete - DELETE
    
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session


from pydantic import BaseModel    
from typing import List, Optional

app = FastAPI() 

#database setup
engine = create_engine("sqlite:///./test.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) 
Base = declarative_base()


#database model
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    role = Column(String, index=True)



Base.metadata.create_all(engine)

#Pydantic schemas
class UserCreate(BaseModel):
    name: str
    email: str
    role: Optional[str] = None
    
    
class userResponse(BaseModel):
    id: int
    name: str
    email: str
    role: Optional[str] = None

    class Config:
        from_attributes = True    




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  


get_db()

  

@app.get("/users/{user_id}", response_model=userResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/users/", response_model=userResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(name=user.name, email=user.email, role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

#update user
@app.put("/users/{user_id}", response_model=userResponse)
def update_user(user_id: int, user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.id == user_id).first()
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")

    existing_user.name = user.name
    existing_user.email = user.email
    existing_user.role = user.role
    db.commit()
    db.refresh(existing_user)
    return existing_user

#delete user
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    return {"detail": "User deleted successfully"}

#get all users
@app.get("/users/", response_model=List[userResponse])
def get_users( db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users