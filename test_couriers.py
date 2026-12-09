"""Тесты клиента курьеров."""

import os

import pytest
import requests
from dotenv import load_dotenv

from api_client import CourierAPIClient
from models import CourierModel

load_dotenv()


@pytest.fixture(scope="session")
def client():
    """Создаёт клиент API один раз для всех тестов."""
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def new_courier_data():
    """Возвращает данные для создания курьера."""
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79997654321",
    }


@pytest.mark.usefixtures("fake_server")
class TestCourierClient:
    
    def test_get_courier_by_id(self, client):
        """Получает курьера и валидирует его моделью."""
        courier = client.get_courier_by_id(1)
        validated = CourierModel(**courier)
        
        assert validated.id == 1
        assert validated.first_name == "Иван"

    def test_create_courier(self, client, new_courier_data):
        """Создаёт курьера с переданными данными."""
        result = client.create_courier(new_courier_data)
        assert "id" in result
        assert result["first_name"] == new_courier_data["first_name"]

    def test_get_nonexistent_courier_raises(self, client):
        """Ожидает HTTPError при запросе несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(99999)

    def test_delete_then_get_returns_404(self, client):
        """Удаляет курьера и проверяет, что GET возвращает 404."""
        created = client.create_courier({"first_name": "Для удаления", "phone": "+79990001122"})
        courier_id = created["id"]
        
        client.delete_courier(courier_id)
        
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(courier_id)

    def test_update_courier(self, client):
        """Проверяет обновление курьера (AAA)."""
        created = client.create_courier({"first_name": "Старое имя", "phone": "+79990001122"})
        courier_id = created["id"]
        new_data = {"first_name": "Новое имя"}
        
        updated = client.update_courier(courier_id, new_data)
        
        assert updated["first_name"] == "Новое имя"
        assert updated["id"] == courier_id

    def test_create_courier_without_first_name_raises(self, client):
        """Негативный: создание без обязательного поля first_name."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.create_courier({"phone": "+79990001122"})

    def test_update_nonexistent_courier_raises(self, client):
        """Негативный: обновление несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.update_courier(99999, {"first_name": "Несуществующий"})