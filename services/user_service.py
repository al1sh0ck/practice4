from typing import List
from models import UserResponse
from repositories.user_repository import UserRepository

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def create_user(self, name: str) -> UserResponse:
        return self.user_repository.save(name)

    def get_users(self) -> List[UserResponse]:
        return self.user_repository.get_all()