from dataclasses import dataclass

from environs import Env


@dataclass
class App:
    project_name: str
    version: str


# Описание настроек подключения к БД
@dataclass
class Database:
    host: str        # Хост БД
    user: str        #
    password: str    # Пароль от БД
    db_name: str     # Название БД
    db_port: str


# Основной конфиг приложения
@dataclass
class Config:
    database: Database      # Данные для подключения к БД
    app: App


# Функция загрузки конфигурации
def load_config(path: str | None = None) -> Config:
    # Инициализация окружения
    env = Env()
    env.read_env(path)

    # Возврат конфигурации
    return Config(
        database=Database(
            host=env("DB_HOST"),            # Хост БД
            user=env("DB_USER"),            #
            password=env("DB_PASSWORD"),    # Пароль от БД
            db_name=env("DB_NAME"),         # Название БД
            db_port=env("DB_PORT")
        ),
        app=App(
            project_name=env("PROJECT_NAME"),
            version=env("VERSION")
        )
    )
