DISCLAIMER:
MediaVault will prompt protection pop ups by windows and mac due to being unsigned. Windows can choose to run the app anyways but mac will require
going into the settings and allowing it to open.

HOW TO DOWNLOAD:

General - Download the zip file from the releases tab and run the app file.

From editor - Make sure you have PyInstaller installed and run either command in the terminal of your editor

Windows: py -m PyInstaller --onedir --windowed --name MediaVault --add-data "data:data" main.py

MacOS: python3 -m PyInstaller --onedir --windowed --name MediaVault --add-data "data:data" main.py

This will create an executable in the directory the terminal describes.

Alternatively you can run a command inside your editor to run the application inside without building an executable with

Windows: py main.py

MacOS: python3 main.py

The save location for the data files regarding user collections is in 

Windows: C:\Users\<username>\MediaVault\data\

macOS: ~/MediaVault/data/
