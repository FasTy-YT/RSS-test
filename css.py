from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

style_sheet = """QMainWindow{
         background-color: #f0f0f0                  
        }
        #header {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
                padding: 15px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2ecc71);
                color: white;
                border-radius: 10px;
                margin: 5px;
            }
            
        #classLabel, #countLabel {
                font-size: 14px;
                font-weight: bold;
                padding: 5px 10px;
                background-color: #ecf0f1;
                border-radius: 5px;
            }
            
        #mainButton {
                font-size: 18px;
                font-weight: bold;
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 15px;
                margin: 10px;
            }
            
        #mainButton:hover {
                background-color: #2980b9;
            }
            
        #mainButton:pressed {
                background-color: #1c5a7a;
            }
            
        #resultTitle {
                font-size: 16px;
                font-weight: bold;
                color: #7f8c8d;
                margin-top: 10px;
            }
            
        #resultDisplay {
                font-size: 32px;
                font-weight: bold;
                color: #e74c3c;
                background-color: white;
                border: 3px solid #3498db;
                border-radius: 10px;
                padding: 20px;
                min-height: 80px;
                margin: 10px;
            }
            
        #statsLabel {
                font-size: 14px;
                color: #95a5a6;
                font-style: italic;
            }
            
        #listTitle {
                font-size: 14px;
                font-weight: bold;
                color: #34495e;
            }
            
        QListWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
            
        QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #ecf0f1;
            }
            
        QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            
        QPushButton {
                padding: 8px 15px;
                border-radius: 5px;
                border: none;
                font-weight: bold;
            }
            
        QPushButton:hover {
                opacity: 0.9;
            }
            
        #footer {
                font-size: 12px;
                color: #95a5a6;
                margin-top: 20px;
                padding: 10px;
            }
"""