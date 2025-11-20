from typing import List

import psycopg2


class DBManager:
    """Класс для сортировки данных"""

    def __init__(self, database_name: str, params: dict):
        """Инициализация"""
        self.database_name = database_name
        self.params = params

    def get_companies_and_vacancies_count(self) -> List:
        """Метод, который возвращает список компаний с количеством вакансий у каждой."""
        conn = psycopg2.connect(dbname=self.database_name, **self.params)

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT companies.title, COUNT(vacancies.vacancy_id) FROM companies
                LEFT JOIN vacancies ON companies.company_id=vacancies.company_id
                GROUP BY companies.title 
                """
            )
            result = cur.fetchall()
        conn.close()
        return result

    def get_all_vacancies(self) -> List:
        """Метод, который возвращает список всех вакансий."""
        conn = psycopg2.connect(dbname=self.database_name, **self.params)

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT companies.title company,
                vacancies.title vacancy,
                vacancies.salary,
                vacancies.vacancy_url
                FROM vacancies
                LEFT JOIN companies ON companies.company_id=vacancies.company_id                
                """
            )
            result = cur.fetchall()

        conn.close()
        return result

    def get_avg_salary(self) -> List:
        """Метод, который возвращает среднюю зарплату по вакансиям"""
        conn = psycopg2.connect(dbname=self.database_name, **self.params)

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT AVG(salary)
                FROM vacancies
                """
            )
            result = cur.fetchall()

        conn.close()
        return result

    def get_vacancies_with_higher_salary(self) -> List:
        """ "Метод, который возвращает все вакансии, у которых зарплата выше средней по вакансиям"""
        conn = psycopg2.connect(dbname=self.database_name, **self.params)

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT companies.title company,
                vacancies.title vacancy,
                vacancies.salary,
                vacancies.vacancy_url
                FROM vacancies
                LEFT JOIN companies ON companies.company_id=vacancies.company_id 
                WHERE vacancies.salary > (SELECT AVG(salary) FROM vacancies)      
                """
            )
            result = cur.fetchall()

        conn.close()
        return result

    def get_vacancies_with_keyword(self, keyword: str) -> List:
        """Возвращает список всех вакансий, в названии которых
        содержатся переданные в метод слова, например python"""
        conn = psycopg2.connect(dbname=self.database_name, **self.params)

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT companies.title company,
                vacancies.title vacancy,
                vacancies.salary,
                vacancies.vacancy_url
                FROM vacancies
                LEFT JOIN companies ON companies.company_id=vacancies.company_id 
                WHERE vacancies.title ILIKE %s""",
                (f"%{keyword}%",),
            )
            result = cur.fetchall()

        conn.close()
        return result
