from fastapi import APIRouter, status
from typing import List
from models import UserCreate, UserResponse
from services.user_service import UserService
from dependencies import user_repository

router = APIRouter(prefix="/users", tags=["Users"])
user_service = UserService(user_repository)

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate):
    return user_service.create_user(user_data.name)

@router.get("", response_model=List[UserResponse], status_code=status.HTTP_200_OK)
def get_users():
    return user_service.get_users()