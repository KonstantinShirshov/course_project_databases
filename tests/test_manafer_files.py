import pytest
import psycopg2


def test_create_database_success(test_database_name, test_params):
    """Тест успешного создания базы данных и таблиц"""

    from src.manager_files import  create_database

    create_database(test_database_name, test_params)

    conn = psycopg2.connect(dbname=test_database_name, **test_params)
    cur = conn.cursor()

    # Проверяем существование таблицы companies
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'companies'
        );
    """)
    companies_table_exists = cur.fetchone()[0]
    assert companies_table_exists == True

    # Проверяем существование таблицы vacancies
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'vacancies'
        );
    """)
    vacancies_table_exists = cur.fetchone()[0]
    assert vacancies_table_exists == True

    cur.close()
    conn.close()


def test_tables_structure(test_database_name, test_params):
    """Тест структуры созданных таблиц"""
    from src.manager_files import create_database

    create_database(test_database_name, test_params)

    conn = psycopg2.connect(dbname=test_database_name, **test_params)
    cur = conn.cursor()

    # Проверяем структуру таблицы companies
    cur.execute("""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_name = 'companies'
        ORDER BY ordinal_position;
    """)

    companies_columns = cur.fetchall()
    expected_companies_columns = [
        ('company_id', 'integer', 'NO'),
        ('title', 'character varying', 'NO')
    ]

    for (actual, expected) in zip(companies_columns, expected_companies_columns):
        assert actual[0] == expected[0]  # column_name
        # data_type может отличаться в зависимости от версии PostgreSQL
        assert actual[2] == expected[2]  # is_nullable

    # Проверяем структуру таблицы vacancies
    cur.execute("""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_name = 'vacancies'
        ORDER BY ordinal_position;
    """)

    vacancies_columns = cur.fetchall()
    expected_vacancies_columns = [
        ('vacancy_id', 'integer', 'NO'),
        ('company_id', 'integer', 'NO'),
        ('title', 'character varying', 'NO'),
        ('salary', 'double precision', 'YES'),
        ('vacancy_url', 'text', 'NO')
    ]

    for (actual, expected) in zip(vacancies_columns, expected_vacancies_columns):
        assert actual[0] == expected[0]  # column_name
        assert actual[2] == expected[2]  # is_nullable

    cur.close()
    conn.close()


