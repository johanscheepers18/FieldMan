from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QGridLayout, QWidget, QLabel, QGroupBox, QPushButton, QMainWindow, QLineEdit, QComboBox, QScrollArea, QDateEdit
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings, QWebEnginePage, QWebEngineProfile
from PyQt6.QtCore import QUrl, Qt

from config import filePath, widgetHeight, widgetWidth
from map import GenerateMap
from handlers import handleFieldExport, handleFieldInfo, db
from database import DataBase

from shapely import Polygon
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import geopandas as gpd
import ast

class FieldsWidget(QWidget):
    def __init__(self):
        super().__init__()
        widget_layout = QVBoxLayout()

        # Header above fields list.
        header = QWidget()
        header_layout = QHBoxLayout()
        try:
            farm_name = QLabel(f"Farm Name: {DataBase.getFarmName()}")
        except TypeError:
            farm_name = QLabel(" ")

        add_field = QPushButton("Add Field")
        add_field.setFixedWidth(widgetWidth(0.1))
        add_field.clicked.connect(self.displayAddWindow)
        header_layout.addWidget(farm_name)
        header_layout.addWidget(add_field)
        header.setLayout(header_layout)

        # Allows field list to be scrollable
        self.field_scroll = QScrollArea()
        # List of fields
        self.field_list = QGroupBox()
        self.field_list_layout = QVBoxLayout(self.field_list)
        self.field_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignCenter)

        self.field_scroll.setFixedHeight(widgetHeight(0.5))
        self.field_scroll.setFixedWidth(widgetWidth(0.52))
        self.field_scroll.setWidget(self.field_list)
        self.field_scroll.setWidgetResizable(True)

        db.closeAdd.connect(self.updateFields)

        try:
            self.updateFields()

        except IndexError:
            pass
        

        widget_layout.addWidget(header)
        widget_layout.addWidget(self.field_scroll)
        self.setLayout(widget_layout)

    def displayAddWindow(self):
        self.addWindow = AddFieldWindow()

        self.addWindow.show()

    def clearLayout(self):
        while self.field_list_layout.count():
            item = self.field_list_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def updateFields(self):
        self.clearLayout()

        for fields in DataBase.fetchFields():
            for field in fields:
                self.field_list_layout.addWidget(FieldCard(field[1], field[2], field[3], field[4],  field[5]))

# Pop-out window that allows the user to add a new field to the list
class AddFieldWindow(QMainWindow):
    GenerateMap("add")
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Add Field")

        window = QWidget()
        self.setCentralWidget(window)
        window_layout = QHBoxLayout()
        
        # adds the generated map to the Dashboard
        field_profile = QWebEngineProfile(self)
        self.field_view = QWebEngineView()
        field_profile.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        self.field_view.setPage(QWebEnginePage(field_profile, self.field_view))
        field_profile.downloadRequested.connect(handleFieldExport)
        window_layout.addWidget(self.field_view)
        self.field_view.load(QUrl.fromLocalFile(filePath("add.html")))

        field_info = QGroupBox("Field Info:")
        field_layout = QGridLayout(field_info)

        field_name_label = QLabel("Field Name: ")
        field_layout.addWidget(field_name_label, 0, 0)

        self.field_name = QLineEdit()
        field_layout.addWidget(self.field_name, 0, 1)

        field_crop_label = QLabel("Current Crop/Mix: ")
        field_layout.addWidget(field_crop_label, 1, 0)
        self.field_crop = QLineEdit()
        field_layout.addWidget(self.field_crop, 1, 1)


        status_options = ["Active", "Resting", "Prep", "Planted", "Harvested", "Sprayed", "Fertilized", "Inactive"]
        status_label = QLabel("Current Status: ")
        field_layout.addWidget(status_label, 2, 0)
        self.field_status = QComboBox()
        self.field_status.addItems(status_options)
        field_layout.addWidget(self.field_status, 2, 1)

        submit_button = QPushButton("Save")
        field_layout.addWidget(submit_button, 3, 0, 1, 2)
        submit_button.clicked.connect(self.handleDownload)

        window_layout.addWidget(field_info)

        window.setLayout(window_layout)
        
        db.closeAdd.connect(self.close)


    def handleDownload(self):
        js = """
        var currentUrl = window.location.href;
        
        // Check if the current file name is the one you want to export from
        if (currentUrl.includes("add.html")) {
            var btn = document.getElementById("export");
            if (btn) {
                btn.click();
            } else {
                console.log("Export button not found on this page");
            }
        } else {
            console.log("Wrong map file active. Blocked click to prevent overwrite.");
        }
        """
        self.field_view.page().runJavaScript(js)

        handleFieldInfo(self.field_name.text(),self.field_crop.text(),self.field_status.currentText())

class FieldCard(QGroupBox):
    def __init__(self, fieldname, area, crop, status, coords):
        super().__init__()

        self.setFixedHeight(widgetHeight(0.15))
        self.setFixedWidth(widgetWidth(0.5))

        self.card_layout = QHBoxLayout()
        refined_coords = ast.literal_eval(coords)
        polygon = Polygon(refined_coords)

        self.gdf = gpd.GeoDataFrame(index=[0], crs='epsg:4326', geometry=[polygon])

        self.fig = Figure(figsize=(1,1), dpi=100)
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)

        self.ax.axis('off')

        self.field_info = QGroupBox()
        self.field_info_layout = QGridLayout()
        self.field_info.setFixedWidth(widgetWidth(0.3))

        self.field_name = QLabel(f"Field Name: {fieldname}")
        self.field_info_layout.addWidget(self.field_name, 0, 0)

        self.field_area = QLabel(f"Field Area: {area}")
        self.field_info_layout.addWidget(self.field_area, 0, 1)

        self.field_crop = QLabel(f"Current Crop: {crop}")
        self.field_info_layout.addWidget(self.field_crop, 1, 0)

        self.field_status = QLabel(f"Field Status: {status}")
        self.field_info_layout.addWidget(self.field_status, 1, 1)

        self.field_details = QPushButton("View Field Details")
        self.field_info_layout.addWidget(self.field_details, 2, 0, 1, 2)
        self.field_details.clicked.connect(lambda: self.displayFieldDetails(fieldname, area, crop, status))


        self.field_info.setLayout(self.field_info_layout)
        self.card_layout.addWidget(self.canvas)
        self.card_layout.addWidget(self.field_info)
        self.setLayout(self.card_layout)

        self.drawPoly()

    def drawPoly(self):

        self.gdf.plot(ax=self.ax, color='skyblue', edgecolor='black')
        self.canvas.draw()

    def displayFieldDetails(self, fieldname, area, crop, status):
        print(fieldname)

        self.details_wind = viewFieldDetails(fieldname, area, crop, status)
        self.details_wind.show()
        

class viewFieldDetails(QMainWindow):
    def __init__(self, fieldname, area, crop, status):
        super().__init__()

        window = QWidget()
        self.setCentralWidget(window)

        self.window_layout = QVBoxLayout()

        self.field_details = QGroupBox()
        self.field_details_layout = QHBoxLayout()

        self.field_name = QLabel(f"Field: {fieldname}")
        self.field_area = QLabel(f"Area: {area}")
        self.field_crop = QLabel(f"Current Crop: {crop}")
        self.field_status = QLabel(f"Current Status: {status}")
        job_add = QPushButton("Add Job")

        job_add.clicked.connect(lambda: self.addJob(fieldname))

        self.field_details_layout.addWidget(self.field_name)
        self.field_details_layout.addWidget(self.field_area)
        self.field_details_layout.addWidget(self.field_crop)
        self.field_details_layout.addWidget(self.field_status)
        self.field_details_layout.addWidget(job_add)

        self.field_details.setLayout(self.field_details_layout)

        self.field_job_list = QGroupBox()
        self.field_job_list_layout = QVBoxLayout()

        self.job_list_header = QGroupBox()
        self.job_list_header_layout = QHBoxLayout()

        job_date = QLabel("Date")
        job = QLabel("Category")
        job_crop = QLabel("Crop")
        job_context = QLabel("Job")
        job_person = QLabel("Performed by")

        self.job_list_header_layout.addWidget(job_date)
        self.job_list_header_layout.addWidget(job)
        self.job_list_header_layout.addWidget(job_crop)
        self.job_list_header_layout.addWidget(job_context)
        self.job_list_header_layout.addWidget(job_person)

        self.job_list_content = QWidget()
        self.job_list_content_layout = QVBoxLayout()

        # self.jobs = db.fetchJobs(fieldname)

        # print(self.jobs)

        # if self.jobs:
        #     for job in self.jobs:
        #         self.job_list_content_layout.addWidget(QLabel(job[2]))
        #         self.job_list_content_layout.addWidget(QLabel(job[3]))
        #         self.job_list_content_layout.addWidget(QLabel(job[4]))
        #         self.job_list_content_layout.addWidget(QLabel(job[5]))
        #         self.job_list_content_layout.addWidget(QLabel(job[6]))

        self.updateList(fieldname)
                
        self.job_list_content.setLayout(self.job_list_content_layout)


        self.job_list_header.setLayout(self.job_list_header_layout)
        self.field_job_list_layout.addWidget(self.job_list_header)

        self.field_job_list.setLayout(self.field_job_list_layout)

        self.window_layout.addWidget(self.field_details)
        self.window_layout.addWidget(self.field_job_list)
        self.window_layout.addWidget(self.job_list_content)

        window.setLayout(self.window_layout)

        
        db.closeJob.connect(lambda: self.updateList(fieldname))

    def addJob(self, fieldname):
        self.addWind = AddJobWindow(fieldname)

        self.addWind.show()

    def clearLayout(self):
        while self.job_list_content_layout.count():
            item = self.job_list_content_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def updateList(self, name):
        self.clearLayout()

        self.jobs = db.fetchJobs(name)
        if self.jobs:
            for job in self.jobs:
                self.job_list_content_layout.addWidget(JobCard(job[2], job[3], job[4], job[5], job[6]))

class JobCard(QGroupBox):
    def __init__(self, date, job, crop, status, person):
        super().__init__()
        self.cardLayout = QHBoxLayout()

        self.date = QLabel(date)
        self.job = QLabel(job)
        self.crop = QLabel(crop)
        self.status = QLabel(status)
        self.person = QLabel(person)

        self.cardLayout.addWidget(self.date)
        self.cardLayout.addWidget(self.job)
        self.cardLayout.addWidget(self.crop)
        self.cardLayout.addWidget(self.status)
        self.cardLayout.addWidget(self.person)

        self.setLayout(self.cardLayout)

        

class AddJobWindow(QMainWindow):
    def __init__(self,fieldname):
        super().__init__()
        window = QWidget()
        self.setCentralWidget(window)

        self.window_layout = QVBoxLayout()

        header_text = QLabel(f"Add Job For {fieldname}:")

        self.window_layout.addWidget(header_text)

        job = QLineEdit()
        crop = QLineEdit()
        work = QLineEdit()
        date = QDateEdit()
        person = QLineEdit()

        dict = {"Job Category: ": job,"Crop Type: ": crop,"Field Work Context: ": work,"Job Completion Date: ": date,"Performed By: ": person}

        for key in dict:
            widget = QWidget()
            layout = QHBoxLayout()

            layout.addWidget(QLabel(key))
            layout.addWidget(dict[key])

            widget.setLayout(layout)

            self.window_layout.addWidget(widget)

        self.submit = QPushButton("Add Job")
        self.submit.clicked.connect(lambda: self.createJob(fieldname, job.text(), crop.text(), work.text(), date.text(), person.text()))

        self.window_layout.addWidget(self.submit)

        window.setLayout(self.window_layout)

        db.closeJob.connect(self.close)

    def createJob(self, fieldname, job, crop, work, date, person):
        print(f"CREATE JOB FUNCTION: {fieldname, job, crop, work, date, person}")
        db.addJobs(fieldname, date, job, crop, work, person)




        



