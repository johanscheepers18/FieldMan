from PyQt6.QtWidgets import QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel, QLineEdit, QPushButton, QDialog
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtCore import QUrl
from PyQt6.QtCore import QThread
from pathlib import Path
import sys

from config import filePath, widgetHeight, widgetWidth

from map import GenerateMap, MapWorker
from fields import FieldsWidget
from handlers import handleHomeExport, db
from database import DataBase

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
        test_weather = QGroupBox("Weather")
        test_weather.setFixedHeight(widgetHeight(0.2))
        test_weather_layout = QHBoxLayout()
        test_weather.setLayout(test_weather_layout)
        self.mainLayout.addWidget(test_weather, 1, 0, 1, 2)


        mainwindow.setLayout(self.mainLayout)

        if DataBase.checkFarmExist():
            pass

        else:
            startWindow = CreateFarm(self)
            startWindow.show()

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
        DataBase()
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
        DataBase.addFarm(name)

        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())