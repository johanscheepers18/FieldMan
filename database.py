import sqlite3 as sql
from config import filePath
from PyQt6.QtCore import QObject, pyqtSignal

path = filePath("fieldman.db")

class DataBase(QObject):
    updateMap = pyqtSignal()
    closeAdd = pyqtSignal()
    closeJob = pyqtSignal()
    def __init__(self):
        super().__init__()

        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS fields(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       fieldname TEXT NOT NULL,
                       area FLOAT NOT NULL,
                       crop TEXT,
                       status TEXT,
                       geometry TEXT
                       )
                       """)
        
        cursor.execute("""
                        CREATE TABLE IF NOT EXISTS farm(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       farmname TEXT NOT NULL,
                       area TEXT,
                       home TEXT
                       )
                       """)
        
        cursor.execute("""
                      CREATE TABLE IF NOT EXISTS fieldwork(
                      id INTEGER PRIMARY KEY AUTOINCREMENT,
                      field_id INTEGER NOT NULL,
                      work_date DATE NOT NULL DEFAULT CURRENT_DATE,
                      job_title TEXT NOT NULL,
                      crop TEXT NOT NULL,
                      description TEXT,
                      person TEXT
                      )
                      """)

        
        conn.commit()
        conn.close()

    def checkFarmExist(self):
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("SELECT farmname FROM farm WHERE id=? AND farmname IS NOT NULL AND farmname != '';", (1,))

        exists = cursor.fetchone()

        conn.close()

        if exists:
            return True

        else:
            return False

    def addFarm(self, name): 
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                            INSERT INTO farm (farmname, area, home)
                            VALUES (?, ?, ?)
                            """, (name, "ADD FIELDS", "ADD HOME"))
        conn.commit()
        conn.close()

    def addFarmCoords(self, coords):
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                        UPDATE farm
                        SET home = (?)
                        WHERE id = 1
                        """, (str(coords),))
        conn.commit()
        conn.close()
        self.updateMap.emit()

    def getFarm():
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                        SELECT home FROM farm
                        """)
        
        farmData = cursor.fetchall()
        
        conn.commit()
        conn.close()
        return farmData
    
    def getFarmName():
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                        SELECT farmname FROM farm
                        """)
        
        farmName = cursor.fetchone()
        conn.commit()
        conn.close()
        return farmName[0]
    
    def addField(self, name, area, crop, status, coords):
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                       INSERT INTO fields (fieldname, area, crop, status, geometry)
                       VALUES (?, ?, ?, ?, ?)""", (name, area, crop, status, coords))
        
        conn.commit()
        conn.close()


        self.updateMap.emit()
        self.closeAdd.emit()

    def fetchFields():
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                        SELECT * FROM fields
                        """)
        
        fields = cursor.fetchall()

        conn.commit()
        conn.close()

        return [fields]
    
    def fetchFieldCoords():
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""
                        SELECT geometry FROM fields
                        """)
        
        geo = cursor.fetchall()

        conn.commit()
        conn.close()

        return geo
    
    def findFieldId(self, fieldname):
        conn = sql.connect(path)
        cursor = conn.cursor()

        cursor.execute("""SELECT id FROM fields WHERE fieldname = (?)""", (fieldname,))
        row = cursor.fetchone()

        field_id = row[0]

        conn.commit()
        conn.close()

        return field_id
    
    def addJobs(self, fieldname, date, job_title, crop, description, person):
        conn = sql.connect(path)
        cursor = conn.cursor()

        field_id = self.findFieldId(fieldname)

        cursor.execute("""INSERT INTO fieldwork (field_id, work_date, job_title, crop, description, person)
                       VALUES (?, ?, ?, ?, ?, ?)""", (field_id, date, job_title, crop, description, person,))
        
        conn.commit()
        conn.close()

        self.closeJob.emit()

    def fetchJobs(self, fieldname):
        conn = sql.connect(path)
        cursor = conn.cursor()

        field_id = self.findFieldId(fieldname)

        cursor.execute("SELECT * FROM fieldwork WHERE field_id = (?)", (field_id,))

        rows = cursor.fetchall()

        jobs = []

        conn.commit()
        conn.close()

        if rows is not None:
            for row in rows:
                jobs.append(row)

            return jobs
        
        else:
            return False