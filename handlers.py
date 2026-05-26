import os, time, threading, json, geopandas as gpd
from shapely.geometry import Polygon
from database import DataBase
from config import filePath


path = filePath("temp.geojson")
fieldPath = filePath("tempField.json")

db = DataBase()

state = ""

def downloadFile(download):
    download.setDownloadDirectory(os.path.dirname(path))
    download.setDownloadFileName(os.path.basename(path))
    download.accept()

    threading.Thread(target=checkFile, daemon=True).start()

def handleHomeExport(download):
    global state
    state = "home"
    downloadFile(download)

def handleFieldExport(download):
    global state
    state = "field"
    downloadFile(download)

def handleFieldInfo(name, crop, status):
    data = {"name": str(name), "crop": str(crop), "status": str(status)}
    with open(fieldPath, 'w') as file:
        json.dump(data, file)

# checks if the file exists, then the decides which function to call based on what data is inside the file.
def checkFile():
    timecount = 0
    while not os.path.exists(path):
        time.sleep(0.5)
        timecount += 0.5

    with open(path, 'r') as file:
            geodata = json.load(file)
    
    if state == "home":
        found_home = False

        os.remove(path)
        for feature in geodata['features']:
            if feature['geometry']['type'] == "Point":
                addHome(feature['geometry']['coordinates'])
                found_home = True
                break
        # this enables the user to delete their home point.
        if not found_home:
            addHome("Add Home")

    elif state == "field":
        data = []
        for feature in geodata['features']:
            for coords in feature['geometry']['coordinates'][0]:
                pt = tuple(coords)
                data.append(pt)

        with open(fieldPath, 'r') as field:
            fieldData = json.load(field)

        fieldCons = []
        for key, value in fieldData.items():
            fieldCons.append(value)

        fieldCons.append(calculatePolyArea(data))

        addFieldInfo(fieldCons[0], fieldCons[-1], fieldCons[1], fieldCons[2], str(data))

        os.remove(path)
        os.remove(fieldPath)


def calculatePolyArea(coords):
    poly = Polygon(coords)
    gdf = gpd.GeoDataFrame(index=[0], crs="EPSG:4326", geometry=[poly])
    gdf = gdf.to_crs(epsg=32735)
    gdf["area_m2"] = gdf.area
    area = round(float((gdf["area_m2"] / 10**4).iloc[0]),2)
    return(area)

def addHome(coords):
    print("ADD COORDS TO HOME")
    db.addFarmCoords(coords)

def addFieldInfo(name, area, crop, status, coords):
    print("ADD FIELD")
    db.addField(name, area, crop, status, coords)

