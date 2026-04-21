
import requests
from models import User, Order, get_session

WEATHER_API_URL = "https://wttr.in/{city}?format=j1"

def get_weather(city: str) -> dict:
    response = requests.get(WEATHER_API_URL.format(city=city), timeout=5)
    response.raise_for_status()

    data = response.json()
    temp = float(data["current_condition"][0]["temp_C"])
    weather_code = int(data["current_condition"][0]["weatherCode"])

    if weather_code in [296, 299, 302, 305, 308, 353, 356, 359]:
        condition = "rain"
    elif weather_code in [179, 182, 185, 227, 230, 317, 320, 323, 326, 329, 332, 335, 338, 371, 374, 377]:
        condition = "snow"
    else:
        condition = "sunny"

    return {"temperature": temp, "condition": condition}


def suggest_product(weather: dict):
    condition = weather["condition"]

    if condition == "rain":
        return "umbrella"
    elif condition == "snow":
        return "jacket"
    else:
        return "sunglasses"


def create_order(user_id: int, session=None):
    if session is None:
        session = get_session()

    user = session.get(User, user_id)
    if user is None:
        raise ValueError(f"User with id={user_id} not found")

    weather = get_weather(user.city)
    product = suggest_product(weather)

    order = Order(user_id=user_id, product=product)
    session.add(order)
    session.commit()
    session.refresh(order)

    return order
