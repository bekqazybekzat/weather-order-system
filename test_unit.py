
import pytest
from unittest.mock import patch, MagicMock
from service import get_weather, suggest_product, create_order


class TestSuggestProduct:

    def test_rain_returns_umbrella(self):
        assert suggest_product({"condition": "rain"}) == "umbrella"

    def test_sunny_returns_sunglasses(self):
        assert suggest_product({"condition": "sunny"}) == "sunglasses"

    def test_snow_returns_jacket(self):
        assert suggest_product({"condition": "snow"}) == "jacket"

    def test_unknown_condition_returns_sunglasses(self):
        assert suggest_product({"condition": "windy"}) == "sunglasses"



class TestGetWeather:

    def _fake_response(self, weather_code, temp):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "current_condition": [{
                "temp_C": str(temp),
                "weatherCode": str(weather_code),
            }]
        }
        return mock_resp

    @patch("service.requests.get")
    def test_sunny_condition(self, mock_get):
        mock_get.return_value = self._fake_response(weather_code=113, temp=25.0)
        result = get_weather("Almaty")
        assert result["condition"] == "sunny"
        assert result["temperature"] == 25.0

    @patch("service.requests.get")
    def test_rain_condition(self, mock_get):
        mock_get.return_value = self._fake_response(weather_code=296, temp=12.0)
        result = get_weather("London")
        assert result["condition"] == "rain"

    @patch("service.requests.get")
    def test_snow_condition(self, mock_get):
        mock_get.return_value = self._fake_response(weather_code=227, temp=-5.0)
        result = get_weather("Astana")
        assert result["condition"] == "snow"

    @patch("service.requests.get")
    def test_api_failure_raises_exception(self, mock_get):
        mock_get.return_value.raise_for_status.side_effect = Exception("Server Error")
        with pytest.raises(Exception):
            get_weather("Almaty")


class TestCreateOrder:

    def _fake_session(self, user=None):
        session = MagicMock()
        session.get.return_value = user
        return session

    def _fake_user(self, user_id=1, name="Alice", city="Almaty"):
        user = MagicMock()
        user.id = user_id
        user.name = name
        user.city = city
        return user

    @patch("service.get_weather")
    def test_sunny_weather_creates_sunglasses_order(self, mock_weather):
        mock_weather.return_value = {"condition": "sunny", "temperature": 28.0}
        session = self._fake_session(user=self._fake_user())

        create_order(user_id=1, session=session)

        added_order = session.add.call_args[0][0]
        assert added_order.product == "sunglasses"

    @patch("service.get_weather")
    def test_rain_weather_creates_umbrella_order(self, mock_weather):
        mock_weather.return_value = {"condition": "rain", "temperature": 8.0}
        session = self._fake_session(user=self._fake_user())

        create_order(user_id=1, session=session)

        added_order = session.add.call_args[0][0]
        assert added_order.product == "umbrella"

    @patch("service.get_weather")
    def test_snow_weather_creates_jacket_order(self, mock_weather):
        mock_weather.return_value = {"condition": "snow", "temperature": -10.0}
        session = self._fake_session(user=self._fake_user())

        create_order(user_id=1, session=session)

        added_order = session.add.call_args[0][0]
        assert added_order.product == "jacket"

    def test_raises_if_user_not_found(self):
        session = self._fake_session(user=None)
        with pytest.raises(ValueError, match="not found"):
            create_order(user_id=999, session=session)

    @patch("service.get_weather")
    def test_weather_called_with_users_city(self, mock_weather):
        mock_weather.return_value = {"condition": "sunny", "temperature": 20.0}
        session = self._fake_session(user=self._fake_user(city="Almaty"))

        create_order(user_id=1, session=session)

        mock_weather.assert_called_once_with("Almaty")
