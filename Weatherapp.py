import os
import requests
from dotenv import load_dotenv


class WeatherData:
    """Class to store and organize weather information."""

    def __init__(self, city: str, data: dict):
        self.city = city
        self.temperature = data["main"]["temp"]
        self.feels_like = data["main"]["feels_like"]
        self.humidity = data["main"]["humidity"]
        self.description = data["weather"][0]["description"]
        self.wind_speed = data["wind"]["speed"]

    def display(self):
        """Print a formatted summary of the weather data."""
        print("\n" + "=" * 40)
        print(f"  Weather in {self.city}")
        print("=" * 40)
        print(f"  Temperature  : {self.temperature}°C")
        print(f"  Feels Like   : {self.feels_like}°C")
        print(f"  Humidity     : {self.humidity}%")
        print(f"  Condition    : {self.description.capitalize()}")
        print(f"  Wind Speed   : {self.wind_speed} m/s")
        print("=" * 40 + "\n")


class WeatherApp:

    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("API key not found. Please add it to .env file.")

    def get_weather(self, city: str) -> WeatherData:
        """Fetch weather data for a given city."""
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric"
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return WeatherData(city, data)

        except requests.exceptions.ConnectionError:
            raise ConnectionError("No internet connection. Please check your network.")
        except requests.exceptions.Timeout:
            raise TimeoutError("Request timed out. Please try again.")
        except requests.exceptions.HTTPError:
            # response exists here since raise_for_status() was called
            if response.status_code == 401:
                raise ValueError("Invalid API key. Please check your .env file.")
            elif response.status_code == 404:
                raise ValueError(f"City '{city}' not found. Please check the spelling.")
            else:
                raise ValueError(f"API error: HTTP {response.status_code}")
        except requests.exceptions.JSONDecodeError:
            raise ValueError("Invalid response from API. Please try again.")
        except KeyError as e:
            raise ValueError(f"Unexpected API response format. Missing: {e}")


def main():

    try:
        app = WeatherApp()
        city = input("Enter city name: ").strip()

        if not city:
            print("Error: City name cannot be empty.")
            return

        weather = app.get_weather(city)
        weather.display()

    except ValueError as e:
        print(f"Error: {e}")
    except ConnectionError as e:
        print(f"Connection Error: {e}")
    except TimeoutError as e:
        print(f"Timeout Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
