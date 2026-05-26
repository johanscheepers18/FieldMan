import os
import pyautogui
from pathlib import Path

# Creates the FieldMan directory inside the users documents folder.
def filePath(fileName):
    userPath = Path.home() / "Documents" / "FieldMan"
    filePath = os.path.join(userPath, fileName)

    userPath.mkdir(parents=True, exist_ok=True)

    return filePath

def widgetHeight(height):
    screenHeight = pyautogui.size()[1]

    return int(screenHeight*height)

def widgetWidth(width):
    screenWidth = pyautogui.size()[0]

    return int(screenWidth*width)