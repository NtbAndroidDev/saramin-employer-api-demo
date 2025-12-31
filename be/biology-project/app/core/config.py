from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Biology Project API"

    SQLALCHEMY_DATABASE_URI: str = (
        "postgresql+psycopg://admin_user:123456@localhost:5432/biology_db"
    )
    #       ^ user         ^ password         ^ host     ^ db name

    SECRET_KEY: str = "CHANGE_THIS_TO_A_RANDOM_LONG_SECRET"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60


settings = Settings()
