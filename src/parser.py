from abc import ABC, abstractmethod
from typing import Dict, List

import requests


class Parser(ABC):
    """Абстрактный класс для взаимодействия с API приложениями с вакансиями"""

    @abstractmethod
    def connect(self):
        """Подключение"""
        pass

    @abstractmethod
    def get_vacancies(self):
        """Получение вакансий"""
        pass


class HeadHunterAPI(Parser):
    """Класс для работы с Api HeadHunter"""

    def __init__(self) -> None:
        """Инициализация"""
        self.__url = "https://api.hh.ru/vacancies"
        self.headers = {"User-Agent": "HH-User-Agent"}
        self.params = {"text": "", "page": 0, "per_page": 100}
        self.vacancies = []
        self.cache = {}
        self.companies = [
            "2180",
            "1122462",
            "84585",
            "3529",
            "1740",
            "15478",
            "907345",
            "1025275",
            "3776",
            "78638",
        ]

    def connect(self):
        """Метод, который возвращает статус подключения к API"""
        return requests.get(self.__url).status_code

    def __load_vacancy(self) -> List[Dict]:
        """Метод, который выполняет запрос получения вакансий"""
        if self.connect() == 200:
            for company in self.companies:
                self.params["employer_id"] = company
                self.params["page"] = 0
                while self.params.get("page") != 10:
                    try:
                        response = requests.get(
                            self.__url, headers=self.headers, params=self.params
                        )
                        vacancies = response.json()["items"]
                        self.vacancies.extend(vacancies)
                        self.params["page"] += 1
                    except requests.exceptions.RequestException:
                        print(
                            "Возможна проблема с подключением через API к сайту с вакансиями"
                        )
            return self.vacancies

        print("API не доступен")
        return []

    def get_vacancies(self) -> List[Dict]:
        """Метод для получения данных о вакансиях"""

        vacancies = self.__load_vacancy()
        vacancy_list = []
        for vacancy in vacancies:
            dct = {
                "vacancy_id": vacancy.get("id"),
                "company_id": vacancy["employer"].get("id"),
                "title": vacancy.get("name"),
                "salary": self.format_salary(vacancy.get("salary")),
                "vacancy_url": vacancy["alternate_url"],
            }
            vacancy_list.append(dct)

        return vacancy_list

    def get_employers(self):
        """Метод для получения данных о компаниях"""
        employers = []
        for employer_id in self.companies:
            try:
                response = requests.get(
                    f"https://api.hh.ru/employers/{employer_id}",
                    headers=self.headers
                )
                company_info = response.json()
                dct = {"company_id": company_info["id"], "title": company_info["name"]}
                employers.append(dct)
            except requests.exceptions.RequestException:
                print(f"Ошибка при получении данных компании {employer_id}")
                continue  # Продолжаем с следующей компанией
        return employers

    def format_salary(self, salary: dict) -> float | None:
        """Функция, которая форматирует зарплату и возвращает None, если данные о зарплате отсутствуют"""
        if not salary:
            return None
        if salary["from"] and salary["to"]:
            return (salary["from"] + salary["to"]) / 2
        if salary["from"]:
            return salary["from"]
        if salary["to"]:
            return salary["to"]
        return None
