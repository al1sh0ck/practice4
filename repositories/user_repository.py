from typing import List, Optional
from models import UserResponse

class UserRepository:
    def __init__(self):
        self.users = {}  # id -> UserResponse
        self._next_id = 1

    def save(self, name: str) -> UserResponse:
        user_id = self._next_id
        self._next_id += 1
        user = UserResponse(id=user_id, name=name)
        self.users[user_id] = user
        return user

    def get_all(self) -> List[UserResponse]:
        return list(self.users.values())

    def get_by_id(self, user_id: int) -> Optional[UserResponse]:
        return self.users.get(user_id)