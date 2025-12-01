from typing import Any
from .base import BaseAPIException, NotFoundException 


class ExerciseNotFoundException(NotFoundException):
    def __init__(self, detail: str = "Not Found", **kwargs: Any):
        super().__init__(detail, **kwargs)