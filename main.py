from config import config
from src.manager_db import DBManager
from src.manager_files import create_database, save_data_to_database
from src.parser import HeadHunterAPI


def main():
    hh_api = HeadHunterAPI()
    vacancies = hh_api.get_vacancies()
    companies = hh_api.get_employers()
    params = config()
    create_database("head_hunter", params)
    save_data_to_database(vacancies, companies, "head_hunter", params)
    db_data = DBManager("head_hunter", params)

    print(
        f"Список компаний и"
        f"количество вакансий у каждой:"
        f" {db_data.get_companies_and_vacancies_count()}"
    )

    print(
        f"Список всех вакансий с указанием названия компании,"
        f"названия вакансии, зарплаты и ссылки на вакансию:"
        f" {db_data.get_all_vacancies()}"
    )

    print(f"Средняя зарплата по вакансиям: {db_data.get_avg_salary()}")

    print(
        f"Список всех вакансий, у которых зарплата"
        f"выше средней по всем вакансиям:"
        f" {db_data.get_vacancies_with_higher_salary()}"
    )

    print(
        f"Список всех вакансий, в названии которых "
        f"содержатся переданные в метод слова, например python:"
        f" {db_data.get_vacancies_with_keyword('IT')}"
    )


if __name__ == "__main__":
    main()
