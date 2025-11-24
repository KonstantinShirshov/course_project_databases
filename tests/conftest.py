import pytest
import psycopg2
from config import config


@pytest.fixture
def test_params():
    """Параметры подключения к тестовой БД"""
    return config()


@pytest.fixture
def test_database_name():
    """Имя тестовой базы данных"""
    return "test_vacancies_db"


@pytest.fixture(autouse=True)
def cleanup_database(test_database_name, test_params):
    """Очистка базы данных перед каждым тестом"""
    # Подключаемся к postgres для удаления тестовой БД
    conn = psycopg2.connect(dbname="postgres", **test_params)
    cur = conn.cursor()

    # Пытаемся удалить базу данных, если она существует
    try:
        cur.execute(f"DROP DATABASE IF EXISTS {test_database_name}")
    except Exception:
        pass


    cur.close()
    conn.commit()
    conn.close()

    yield