# app/db/base.py
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# import models vào đây để Base biết
from app.models.user import User  # noqa
