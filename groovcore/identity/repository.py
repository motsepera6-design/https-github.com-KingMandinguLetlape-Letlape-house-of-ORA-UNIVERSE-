"""User repository — repository pattern. Postgres adapter slots in later."""
from abc import ABC, abstractmethod
from identity.models import User, Role
from core.config import get_settings


class UserRepository(ABC):
    @abstractmethod
    def get(self, username: str) -> User | None: ...
    @abstractmethod
    def verify_password(self, username: str, password: str) -> bool: ...
    @abstractmethod
    def list_users(self) -> list[User]: ...
    @abstractmethod
    def create(self, user: User, password: str) -> User: ...


class InMemoryUserRepository(UserRepository):
    """Dev bootstrap repo — seeds the sovereign account from env."""

    def __init__(self):
        s = get_settings()
        self._users: dict[str, tuple[User, str]] = {
            s.sovereign_user: (User(username=s.sovereign_user, role=Role.NEO), s.sovereign_password),
        }

    def get(self, username: str) -> User | None:
        entry = self._users.get(username)
        return entry[0] if entry else None

    def verify_password(self, username: str, password: str) -> bool:
        entry = self._users.get(username)
        return bool(entry) and entry[1] == password

    def list_users(self) -> list[User]:
        return [u for u, _ in self._users.values()]

    def create(self, user: User, password: str) -> User:
        if user.username in self._users:
            raise ValueError(f"user {user.username} exists")
        self._users[user.username] = (user, password)
        return user


_repo: UserRepository | None = None


def get_user_repo() -> UserRepository:
    global _repo
    if _repo is None:
        _repo = InMemoryUserRepository()
    return _repo


def reset_user_repo() -> None:
    global _repo
    _repo = None
