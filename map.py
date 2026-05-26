import folium, os, ast
from folium.plugins import Draw
from branca.element import Element
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QObject, pyqtSignal

from database import DataBase
from config import filePath

class GenerateMap():
    def __init__(self, state):
        super().__init__()

        userFields = []

        lon, lat, zoom = 1.9008, 23.6831, 2
        # Boolean to be used in foilum map generation to use the user home coords,
        # if the pointer coords exist in the db
        userHomeExists = False

        # checks if the file exists, and uses the correct vairables accordingly
        try:
            if os.path.exists(filePath("fieldman.db")):
                if DataBase.getFarm() != "ADD HOME":
                    rawData = DataBase.getFarm()[0][0]

                    coords = rawData.strip('[]').split(', ')

                    lon = float(coords[1])
                    lat = float(coords[0])
                    zoom = 13
                    userHomeExists = True
            else:
                pass
        except:
            pass
        if state == "dash":
            farm = DataBase.fetchFieldCoords()
            for fields in farm:
                for field in fields:
                    userFields.append(ast.literal_eval(field))

            print(userFields, f"fields count: {len(userFields)}")

        # two different map draw states based on which map is active(dashboard or add field)
        dash_map_draw = {'polyline': False, 'polygon': False, 'rectangle': False, 'circle': False, 'circlemarker': False, 'marker': True}
        add_field_draw = {'polyline': False, 'polygon': True, 'rectangle': True, 'circle': True, 'circlemarker': False, 'marker': False}

        
        map = folium.Map(location=(lon, lat), zoom_start=zoom, control_scale=True, tiles=None, embed=True)

        folium.TileLayer(
                    tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                    attr="'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'",
                    name="Esri.WorldImagery"
                    ).add_to(map)
        
        if state == "dash":
            if userHomeExists == True:
                dash_map_draw["marker"] = False

                home_marker = folium.FeatureGroup(name="Farm Home").add_to(map)

                for field in userFields:
                    swappedCoords = [[coord[1], coord[0]] for coord in field]
                    folium.Polygon(
                        locations=swappedCoords,
                        color='black',
                        weight=2,
                        fill=True,
                        fill_color='green',
                        fill_opacity=0.5
                    ).add_to(map)

                folium.Marker(
                    location = [lon, lat],
                ).add_to(home_marker)

                draw = Draw(
                    feature_group=home_marker,
                    export=True,
                    draw_options=dash_map_draw,
                    edit_options={
                        'edit': True,
                        'remove':True
                    }
                )
            else:
                draw = Draw(
                    export=True,
                    draw_options = dash_map_draw
                    )
            
            draw.add_to(map)

            custom_js = """
            <script>
            document.addEventListener("DOMContentLoaded", function() {
            var exportBtn = document.getElementById('export');
            if (exportBtn) {
                exportBtn.innerHTML = 'Save';
                }
            });
            </script>
            """

            map.get_root().html.add_child(Element(custom_js))

            map.save(filePath("map.html"))

        elif state == "add":
            draw = Draw(
                export=True,
                filename=filePath("tempdata.geojson"),
                draw_options = add_field_draw
                )
            
            draw.add_to(map)

            map.save(filePath("add.html"), embed=True)


# Class to allow the refresh of the map on a seperate thread.
class MapWorker(QObject):
    doneReloading = pyqtSignal()

    def update(self):
        GenerateMap("dash")
        self.doneReloading.emit()