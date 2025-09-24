from typing import TypeVar, Type, Optional

# 定義泛型型別
T = TypeVar("T")

# 定義單例元類
class Singleton(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

# 定義單例BASE
class SingletonBase(metaclass=Singleton):
    @classmethod
    def get_singleton(cls: Type[T]) -> T:
        return cls()