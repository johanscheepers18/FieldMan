from PyQt6.QtWidgets import QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel, QLineEdit, QPushButton, QDialog, QComboBox, QScrollArea
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtCore import QUrl
from PyQt6.QtCore import QThread
from pathlib import Path
import sys
from datetime import date, timedelta

from config import filePath, widgetHeight, widgetWidth

from map import GenerateMap, MapWorker
from fields import FieldsWidget
from handlers import handleHomeExport, db
from database import DataBase
from weather import GenWeather, CurrentWeatherCard

GenerateMap("dash")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("FieldMan")

        mainwindow = QWidget()
        self.setCentralWidget(mainwindow)

        self.mainLayout = QGridLayout()
    
        # adds the generated map to the Dashboard
        self.map_view = MapWidget()
        self.mainLayout.addWidget(self.map_view, 0,0)
        db.updateMap.connect(self.map_view.refresh)

        # Table that displays all the fields.
        test_field = QGroupBox("Fields")
        test_field_layout = QVBoxLayout()
        test_field.setFixedWidth(widgetWidth(0.54))
        test_field.setLayout(test_field_layout)
        test_field_layout.addWidget(FieldsWidget())
        self.mainLayout.addWidget(test_field,0,1)

        # Weather Widget: Displays current weather data
        self.test_weather = QGroupBox()
        self.test_weather.setFixedHeight(widgetHeight(0.2))
        self.weatherBoxLayout = QVBoxLayout()


        self.weather_header = QGroupBox()
        self.header_layout = QHBoxLayout()
        self.header_layout.setContentsMargins(0,0,0,0)
        self.weather_header.setFixedHeight(widgetHeight(0.03))
        self.header_label = QLabel("Weather: ")
        self.date = QComboBox()
        self.weatherDates()
        self.date.currentTextChanged.connect(self.updateWeather)
        self.header_layout.addWidget(self.header_label)
        self.header_layout.addWidget(self.date)
        self.weather_header.setLayout(self.header_layout)

        self.weather_scroll = QScrollArea()
        self.weather = QWidget()
        self.test_weather_layout = QHBoxLayout()
        self.test_weather_layout.setContentsMargins(0,0,0,0)
        self.test_weather.setLayout(self.weatherBoxLayout)
        self.test_weather_layout.addWidget(CurrentWeatherCard(str(date.today())))
        self.weather.setLayout(self.test_weather_layout)

        self.weather_scroll.setFixedHeight(widgetHeight(0.15))
        self.weather_scroll.setFixedWidth(widgetWidth(0.96))
        self.weather_scroll.setWidget(self.weather)
        self.weather_scroll.setWidgetResizable(True)

        self.weatherBoxLayout.addWidget(self.weather_header)
        self.weatherBoxLayout.addWidget(self.weather_scroll)
        self.mainLayout.addWidget(self.test_weather, 1, 0, 1, 2)


        mainwindow.setLayout(self.mainLayout)

        user_date = str(date.today())
        print("date: ", user_date)

        db.updateMap.connect(lambda: self.updateWeather(user_date))

        if db.checkFarmExist():
            print("Farm exists")
            pass

        else:
            startWindow = CreateFarm(self)
            startWindow.exec()

    def weatherDates(self):
        today = str(date.today())
        current_date = date(int(today[0:4]), int(today[5:7]), int(today[8:10]))
        days = ["Today", "Tomorrow"]

        for i in range(8):
            day = current_date + timedelta(days=i+2)
            days.append(str(day))

        self.date.addItems(days)

    def clearLayout(self):
        while self.test_weather_layout.count():
            item = self.test_weather_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def updateWeather(self, selected_date):
        self.clearLayout()

        arr = DataBase.getFarm()[0][0]
        coords = arr.strip('[]').split(', ')
        GenWeather(coords[0], coords[1])

        userDate = ""

        if selected_date == "Today":
            userDate = str(date.today())

        elif selected_date == "Tomorrow":
            userDate = str(date.today() + timedelta(days=1))

        else:
            userDate = selected_date

        self.getCurrentWeather = CurrentWeatherCard(userDate)
        self.test_weather_layout.addWidget(self.getCurrentWeather)

# MapWidget displays the folium Map.
class MapWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.map_view = QWebEngineView()
        self.map_view.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)

        # Creates a local instance of AddHome
        self.map_view.page().profile().downloadRequested.connect(handleHomeExport)
        self.map_view.load(QUrl.fromLocalFile(filePath("map.html")))

        layout = QVBoxLayout()
        layout.addWidget(self.map_view)
        self.setLayout(layout)

    # Refreshes the map using an external thread to keep the UI Fast.
    def refresh(self):
        print("Refresh Called")
        self.thread = QThread()
        self.worker = MapWorker()
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.update)
        self.worker.doneReloading.connect(self.thread.quit)
        self.worker.doneReloading.connect(lambda: self.map_view.setUrl(QUrl.fromLocalFile(filePath("map.html"))))
        # I use .load() instead of .reload() to prevent any possible cahing issues.
        self.thread.start()

class CreateFarm(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Farm Name")

        layout = QVBoxLayout()

        farm_entry = QWidget()
        farm_entry_layout = QHBoxLayout()
        farm_entry_layout.addWidget(QLabel("Enter The Farm Name: "))
        self.farm_name = QLineEdit()
        farm_entry_layout.addWidget(self.farm_name)
        farm_entry.setLayout(farm_entry_layout)

        submit_farm = QPushButton("Add Farm")

        submit_farm.clicked.connect(lambda: self.insertFarm(self.farm_name.text()))

        layout.addWidget(farm_entry)
        layout.addWidget(submit_farm)

        self.setLayout(layout)

    def insertFarm(self, name):
        db.addFarm(name)

        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())