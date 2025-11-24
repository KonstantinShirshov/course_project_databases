import pytest
import requests
from unittest.mock import Mock, patch
from src.parser import HeadHunterAPI


class TestHeadHunterAPI:
    """Тесты для класса HeadHunterAPI с использованием pytest"""

    @pytest.fixture
    def api(self):
        """Фикстура для создания экземпляра API"""
        return HeadHunterAPI()

    def test_init(self, api):
        """Тест инициализации класса"""
        assert api._HeadHunterAPI__url == "https://api.hh.ru/vacancies"
        assert api.headers == {"User-Agent": "HH-User-Agent"}
        assert api.params == {"text": "", "page": 0, "per_page": 100}
        assert api.vacancies == []
        assert api.cache == {}
        assert len(api.companies) == 10

    @patch('requests.get')
    def test_connect_success(self, mock_get, api):
        """Тест успешного подключения к API"""
        mock_get.return_value.status_code = 200
        result = api.connect()
        assert result == 200
        mock_get.assert_called_once_with(api._HeadHunterAPI__url)

    @patch('requests.get')
    def test_connect_failure(self, mock_get, api):
        """Тест неудачного подключения к API"""
        mock_get.return_value.status_code = 404
        result = api.connect()
        assert result == 404

    def test_format_salary_with_both_values(self, api):
        """Тест форматирования зарплаты с обеими значениями"""
        salary_data = {"from": 50000, "to": 70000}
        result = api.format_salary(salary_data)
        assert result == 60000

    def test_format_salary_with_from_only(self, api):
        """Тест форматирования зарплаты только с 'from'"""
        salary_data = {"from": 50000, "to": None}
        result = api.format_salary(salary_data)
        assert result == 50000

    def test_format_salary_with_to_only(self, api):
        """Тест форматирования зарплаты только с 'to'"""
        salary_data = {"from": None, "to": 70000}
        result = api.format_salary(salary_data)
        assert result == 70000

    def test_format_salary_none(self, api):
        """Тест форматирования зарплаты с None"""
        result = api.format_salary(None)
        assert result is None

    def test_format_salary_empty_dict(self, api):
        """Тест форматирования зарплаты с пустым словарем"""
        result = api.format_salary({})
        assert result is None

    @patch('requests.get')
    def test_get_employers_success(self, mock_get, api):
        """Тест успешного получения данных о компаниях"""

        mock_responses = []
        for company_id in api.companies:
            mock_response = Mock()
            mock_response.json.return_value = {
                "id": company_id,
                "name": f"Company {company_id}"
            }
            mock_responses.append(mock_response)

        mock_get.side_effect = mock_responses

        employers = api.get_employers()

        assert len(employers) == len(api.companies)
        assert mock_get.call_count == len(api.companies)

        for i, employer in enumerate(employers):
            assert employer["company_id"] == api.companies[i]
            assert employer["title"] == f"Company {api.companies[i]}"

    @patch('requests.get')
    def test_get_employers_request_exception(self, mock_get, api):
        """Тест обработки исключения при запросе компаний"""
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")

        employers = api.get_employers()

        assert employers == []

    @patch.object(HeadHunterAPI, 'connect')
    @patch('requests.get')
    def test_get_vacancies_success(self, mock_get, mock_connect, api):
        """Тест успешного получения вакансий"""
        mock_connect.return_value = 200

        # Мокаем ответы для вакансий
        mock_response = Mock()
        mock_response.json.return_value = {
            "items": [
                {
                    "id": "1",
                    "name": "Python Developer",
                    "employer": {"id": "2180"},
                    "salary": {"from": 50000, "to": 70000},
                    "alternate_url": "http://example.com/vacancy/1"
                }
            ]
        }
        mock_get.return_value = mock_response

        vacancies = api.get_vacancies()

        assert len(vacancies) > 0
        vacancy = vacancies[0]
        assert vacancy["vacancy_id"] == "1"
        assert vacancy["title"] == "Python Developer"
        assert vacancy["company_id"] == "2180"
        assert vacancy["salary"] == 60000
        assert vacancy["vacancy_url"] == "http://example.com/vacancy/1"

    @patch.object(HeadHunterAPI, 'connect')
    def test_get_vacancies_api_unavailable(self, mock_connect, api):
        """Тест поведения при недоступности API"""
        mock_connect.return_value = 404

        vacancies = api.get_vacancies()

        assert vacancies == []