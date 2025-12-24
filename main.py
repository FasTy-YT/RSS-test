# main.py
import sys
import os

# Добавляем пути к модулям
sys.path.append(os.path.join(os.path.dirname(__file__), 'models'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'ui'))

from PyQt6.QtWidgets import QApplication
from API.api import Controller
from ui.mainWindow import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Создаем контроллер (он создаст модель внутри себя)
    api = Controller()
    
    # Создаем UI и передаем ему контроллер
    window = MainWindow(api)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()