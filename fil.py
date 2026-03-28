import json
import requests
import os
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor

load_dotenv()
API_KEY = os.getenv("API_KEY")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"


def check_weather(order):
    city = order["city"]
    
    try:
        response = requests.get(BASE_URL, params={
            "q": city,
            "appid": API_KEY
        },timeout=5)
        data = response.json()

        if response.status_code != 200:
            raise Exception(data.get("message", "Unknown error"))

        weather_main = data["weather"][0]["main"]

        if weather_main in ["Rain", "Snow", "Extreme"]:
            order["status"] = "Delayed"
            order["message"] = generate_apology(order["customer"], city, weather_main)
        else:
            order["status"] = "On Time"

    except Exception as e:
        print(f"Error for {city}: {e}")
        order["status"] = "Error"

    return order


def generate_apology(name, city, weather):
    return f"Hi {name}, your order to {city} is delayed due to {weather.lower()}. We appreciate your patience!"


# Loading JSON
with open("orders.json") as f:
    orders = json.load(f)


with ThreadPoolExecutor() as executor:
    updated_orders = list(executor.map(check_weather, orders))


with open("orders_updated.json", "w") as f:
    json.dump(updated_orders, f, indent=2)

print("Processing complete")  
