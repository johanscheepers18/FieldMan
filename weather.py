import requests
from config import filePath
import json
from datetime import datetime, date
from zoneinfo import ZoneInfo
import os
from database import DataBase

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QGroupBox

class GenWeather():
    def __init__(self, long, lat):
        super().__init__()
        url = f'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={lat}&lon={long}'
        headers = {"User-Agent": "FieldMan/Trovixis (contact: support@trovixis.com)"}

        try:
            response = requests.get(url, headers=headers)

            if response.status_code == 429:
                print("Throttled!")
                return None
            response.raise_for_status()
            data = response.json()

            with open(filePath("weather.json"), 'w') as file:
                json.dump(data, file, indent=4)

        except requests.exceptions.RequestException as e:
            print(f"Error! fetching data from Yr: {e}")
            return None
        

class CurrentWeatherCard(QWidget):
    def __init__(self, uDate):
        super().__init__()
        if not os.path.exists(filePath("weather.json")):
            arr = DataBase.getFarm()[0][0]
            coords = arr.strip('[]').split(', ')
            GenWeather(coords[0], coords[1])
        else:
            pass
        with open(filePath("weather.json"), 'r') as file:
            data = json.load(file)

        self.mainLayout = QHBoxLayout()

        for point in data["properties"]["timeseries"]:
            time = point["time"]
            details = point["data"]["instant"]["details"]
            temp = details["air_temperature"]
            windSpeed = details["wind_speed"]

            utc_time = datetime.fromisoformat(time.replace("Z", "+00:00"))

            timeZone = ZoneInfo("Africa/Johannesburg")

            local_time = utc_time.astimezone(timeZone)

            print(uDate)

            if str(local_time)[0:10] == uDate:
                self.indvWidget = QGroupBox()
                self.indvLayout = QVBoxLayout()

                self.time = QLabel(str(local_time)[11:16])
                self.temp = QLabel(f"{str(temp)} °C")
                self.windSpeed = QLabel(f"{str(windSpeed)} KM/H")

                self.indvLayout.addWidget(self.time)
                self.indvLayout.addWidget(self.temp)
                self.indvLayout.addWidget(self.windSpeed)

                self.indvWidget.setLayout(self.indvLayout)
                self.mainLayout.addWidget(self.indvWidget)

        self.setLayout(self.mainLayout)