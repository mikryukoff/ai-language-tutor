from .base import BaseAPIException, NotFoundException
from .users import UserNotFoundException, UserAlreadyExistsException
from .auth import (
    AuthException, 
    InvalidCredentialsException, 
    TokenExpiredException, 
    InvalidTokenException,
    InsufficientPermissionsException
)
from .exercises import ExerciseNotFoundException
from .attempts import AttemptNotFoundException

try:
    from .schemas import *
except ImportError:
    pass

__all__ = [
    # Base
    "BaseAPIException",
    "NotFoundException",
    
    # Users
    "UserNotFoundException", 
    "UserAlreadyExistsException",
    
    # Auth
    "AuthException",
    "InvalidCredentialsException",
    "TokenExpiredException",
    "InvalidTokenException",
    "InsufficientPermissionsException",
    
    # Exercises
    "ExerciseNotFoundException",
    
    # Attempts
    "AttemptNotFoundException",
]