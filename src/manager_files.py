from typing import Any

import psycopg2


def create_database(database_name: str, params: dict) -> None:
    """Создание базы данных и таблиц для сохранения данных о вакансиях и компаниях"""

    conn = psycopg2.connect(dbname="postgres", **params)
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"DROP DATABASE IF EXISTS {database_name}")
    cur.execute(f"CREATE DATABASE {database_name} ENCODING 'UTF8'")

    conn.close()

    conn = psycopg2.connect(dbname=database_name, **params)

    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE companies (
                company_id SERIAL PRIMARY KEY,
                title VARCHAR(255) NOT NULL
            )
        """
        )

    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE vacancies (
                vacancy_id SERIAL PRIMARY KEY,
                company_id INT NOT NULL REFERENCES companies(company_id),
                title VARCHAR(255) NOT NULL,
                salary FLOAT,
                vacancy_url TEXT NOT NULL
            )
        """
        )

    conn.commit()
    conn.close()


def save_data_to_database(
    vacancies: list[dict[str, Any]],
    companies: list[dict[str, Any]],
    database_name: str,
    params: dict,
) -> None:
    """Сохранение данных о компаниях и вакансиях в базу данных"""

    conn = psycopg2.connect(dbname=database_name, **params)

    with conn.cursor() as cur:
        for company in companies:
            cur.execute(
                """
                INSERT INTO companies (company_id, title)
                VALUES (%s, %s)
                ON CONFLICT (company_id) DO NOTHING
                """,
                (company["company_id"], company["title"]),
            )

        for vacancy in vacancies:
            cur.execute(
                """
                INSERT INTO vacancies (vacancy_id, company_id, title, salary, vacancy_url)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    vacancy["vacancy_id"],
                    vacancy["company_id"],
                    vacancy["title"],
                    vacancy["salary"],
                    vacancy["vacancy_url"],
                ),
            )

    conn.commit()
    conn.close()
