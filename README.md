# FieldMan
FieldMan is an open-source agricultural field management tool, that allows for easy job creations and field event tracking.

# Current Features:
<b>-Interactive Maps:</b></br>
--Main Map: Allows the user to add their home point. This map also displays a filled polygon for each field created.</br>
--Add Map: This is a seperate empty satelite map that is used to allow the user to add an field boundary.</br>
<b>-Field Creation</b></br>
<b>-Job Logging linked to individual fields.</b></br>

# Future Features:
-Weather forecast based on the users home-point.</br>
-Audit logs that allows the user to scan through all events on the farm based on certain criteria.</br>
-Suggestions: Gives the user suggestions on what work could be scheduled based on certain circumstances.</br>
# Libraries used:
-PyQt6 for the GUI.</br>
-Folium for the map generation.</br>
-Geopandas & Shapely to convert extracted co-ordinates from Folium to drawable polygons</br>
-SQLite to allow for relational data local storage.</br>
