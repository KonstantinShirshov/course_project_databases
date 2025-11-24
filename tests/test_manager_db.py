import pytest
from unittest.mock import Mock, patch
from src.manager_db import DBManager  # замените your_module на имя вашего модуля


class TestDBManager:

    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.db_manager = DBManager('test_db', {'user': 'test', 'password': 'test'})

    @patch('psycopg2.connect')
    def test_get_companies_and_vacancies_count_returns_correct_data(self, mock_connect):
        """Тест проверяет корректный возврат данных о компаниях и количестве вакансий"""
        # Arrange
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)

        expected_result = [('Company A', 5), ('Company B', 3), ('Company C', 0)]
        mock_cursor.fetchall.return_value = expected_result

        # Act
        result = self.db_manager.get_companies_and_vacancies_count()

        # Assert
        mock_cursor.execute.assert_called_once()
        assert result == expected_result
        mock_conn.close.assert_called_once()

    @patch('psycopg2.connect')
    def test_get_all_vacancies_returns_correct_data(self, mock_connect):
        """Тест проверяет корректный возврат всех вакансий"""
        # Arrange
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)

        expected_result = [
            ('Company A', 'Python Developer', 100000, 'http://example.com/1'),
            ('Company B', 'Java Developer', 90000, 'http://example.com/2')
        ]
        mock_cursor.fetchall.return_value = expected_result

        # Act
        result = self.db_manager.get_all_vacancies()

        # Assert
        assert result == expected_result
        mock_conn.close.assert_called_once()

    @patch('psycopg2.connect')
    def test_get_avg_salary_returns_correct_value(self, mock_connect):
        """Тест проверяет корректное вычисление средней зарплаты"""
        # Arrange
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)

        expected_result = [(95000.0,)]
        mock_cursor.fetchall.return_value = expected_result

        # Act
        result = self.db_manager.get_avg_salary()

        # Assert
        assert result == expected_result

    @patch('psycopg2.connect')
    def test_get_vacancies_with_higher_salary_returns_correct_data(self, mock_connect):
        """Тест проверяет корректный возврат вакансий с зарплатой выше средней"""
        # Arrange
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)

        expected_result = [
            ('Company A', 'Senior Python Developer', 120000, 'http://example.com/1'),
            ('Company C', 'Team Lead', 150000, 'http://example.com/3')
        ]
        mock_cursor.fetchall.return_value = expected_result

        # Act
        result = self.db_manager.get_vacancies_with_higher_salary()

        # Assert
        assert result == expected_result


    @patch('psycopg2.connect')
    def test_get_vacancies_with_keyword_returns_filtered_data(self, mock_connect):
        """Тест проверяет корректную фильтрацию вакансий по ключевому слову"""
        # Arrange
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)

        expected_result = [
            ('Company A', 'Python Developer', 100000, 'http://example.com/1'),
            ('Company B', 'Senior Python Developer', 120000, 'http://example.com/2')
        ]
        mock_cursor.fetchall.return_value = expected_result

        # Act
        result = self.db_manager.get_vacancies_with_keyword("python")

        # Assert
        assert result == expected_result
