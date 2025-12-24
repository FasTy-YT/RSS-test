from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import random
import math
from .wheel import WheelDialog
from .projector import ProjectorWindow
from .ranking_window import RankingWindow

class MainWindow(QMainWindow):
    def __init__(self, api):
        super().__init__()
        self.controller = api
        self.dark_mode = False

        self.last_selected_student = None
        self.selection_history = []
        
        self.init_ui()
        self.apply_theme()
        
        self.result_label.setStyleSheet("font-size: 24px; font-weight: 600; color: #1a1a1a;")
    
    def init_ui(self):
        self.setWindowTitle("🎓 Random Student Selector")
        self.setGeometry(100, 100, 700, 600)
        
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        central.setLayout(main_layout)
        
        self.create_header(main_layout)
        self.create_class_card(main_layout)
        self.create_main_button(main_layout)
        self.create_result_card(main_layout)
        self.create_toolbar(main_layout)
        
        self.update_info()
        
        font = QFont("Segoe UI", 9)
        self.setFont(font)
    
    def create_header(self, layout):
        header_widget = QWidget()
        header_layout = QHBoxLayout()
        header_widget.setLayout(header_layout)
        
        title_container = QWidget()
        title_layout = QHBoxLayout()
        title_container.setLayout(title_layout)
        
        logo = QLabel("🎓")
        logo.setStyleSheet("font-size: 24px;")
        title_layout.addWidget(logo)
        
        title = QLabel("Cлучайный выбор ученика")
        title.setStyleSheet("font-size: 20px; font-weight: 600;")
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        header_layout.addWidget(title_container)
        
        self.theme_toggle = QPushButton("🌙")
        self.theme_toggle.setCheckable(True)
        self.theme_toggle.setFixedSize(40, 40)
        self.theme_toggle.clicked.connect(self.toggle_theme)
        self.theme_toggle.setStyleSheet("""
            QPushButton {
                border-radius: 20px;
                border: 1px solid #d0d0d0;
                background-color: #f0f0f0;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
            QPushButton:checked {
                background-color: #2d2d2d;
                border-color: #404040;
            }
        """)
        
        header_layout.addWidget(self.theme_toggle)
        layout.addWidget(header_widget)
    
    def create_class_card(self, layout):
        self.class_card = QFrame()
        self.class_card.setFixedHeight(100)
        self.class_card.setObjectName("class_card")
        
        card_layout = QHBoxLayout()
        card_layout.setContentsMargins(20, 15, 20, 15)
        
        info_widget = QWidget()
        info_layout = QVBoxLayout()
        info_widget.setLayout(info_layout)
        
        self.class_title = QLabel("Класс: Загрузка...")
        self.class_title.setStyleSheet("font-size: 18px; font-weight: 600; color: #1a1a1a;")
        
        self.class_info = QLabel("Учеников: 0")
        self.class_info.setStyleSheet("font-size: 14px; color: #666666;")
        
        info_layout.addWidget(self.class_title)
        info_layout.addWidget(self.class_info)
        info_layout.addStretch()
        
        card_layout.addWidget(info_widget)
        card_layout.addStretch()
        
        self.class_menu_btn = QPushButton("Сменить класс ▼")
        self.class_menu_btn.setFixedHeight(40)
        self.class_menu_btn.clicked.connect(self.show_class_menu)
        
        card_layout.addWidget(self.class_menu_btn)
        self.class_card.setLayout(card_layout)
        
        layout.addWidget(self.class_card)
    
    def create_main_button(self, layout):
        self.btn_select = QPushButton("🎲 Выбрать случайного ученика")
        self.btn_select.setFixedHeight(70)
        self.btn_select.clicked.connect(self.handle_select_student)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 120, 212, 100))
        shadow.setOffset(0, 4)
        self.btn_select.setGraphicsEffect(shadow)
        
        layout.addWidget(self.btn_select)
    
    def create_result_card(self, layout):
        self.result_card = QFrame()
        self.result_card.setFixedHeight(120)  # Возвращаем оригинальную высоту
        self.result_card.setObjectName("result_card")
        
        result_layout = QVBoxLayout()
        result_layout.setContentsMargins(20, 20, 20, 20)
        
        self.result_label = QLabel("Нажмите кнопку для выбора")
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Всегда устанавливаем 24px
        self.result_label.setStyleSheet("font-size: 24px; font-weight: 600;")
        
        result_layout.addWidget(self.result_label)
        self.result_card.setLayout(result_layout)
        
        layout.addWidget(self.result_card)
    
    def create_toolbar(self, layout):
        self.toolbar = QFrame()
        self.toolbar.setFixedHeight(70)
        
        # Первоначальное применение стиля
        self.update_toolbar_style()
        
        tool_layout = QHBoxLayout()
        tool_layout.setSpacing(10)
        tool_layout.setContentsMargins(15, 10, 15, 10)
        
        buttons = [
            ("➕ Добавить", self.handle_add_student, "#107c10"),
            ("📋 Список", self.class_list_dialog, "#0078d4"),
            ("🗑️ Удалить", self.handle_remove_student, "#d13438"),
            ("🎭 Рейтинг", self.handle_rate_behavior, "#9b59b6"),
            ("🔄 Обновить", self.handle_refresh_data, "#ff8c00"),
            ("💾 Сохранить", self.handle_save_data, "#8661c5"),
            ("🎥 Режим проектора", self.open_projector_mode, "#00bcd4"),
            ("🎡 Колесо", self.wheel_of_fortune_dialog, "#9b59b6"),
        ]
        
        for text, handler, color in buttons:
            btn = QPushButton(text)
            btn.setFixedHeight(40)
            btn.clicked.connect(handler)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 0 15px;
                    font-weight: 500;
                    font-size: 13px;
                }}
                QPushButton:hover {{
                    background-color: {self.darken_color(color)};
                }}
            """)
            tool_layout.addWidget(btn)
        
        self.toolbar.setLayout(tool_layout)
        layout.addWidget(self.toolbar)
    
    def darken_color(self, hex_color):
        colors = {
            "#107c10": "#0a5c0a",
            "#0078d4": "#106ebe",
            "#d13438": "#a4262c",
            "#ff8c00": "#d76b00",
            "#8661c5": "#6d4cae",
            "#9b59b6": "#8e44ad",
        }
        return colors.get(hex_color, hex_color)
    
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme_toggle.setText("☀️" if self.dark_mode else "🌙")
        self.apply_theme()
        self.update_toolbar_style()  # Обновляем стиль тулбара

    def update_toolbar_style(self):
        """Обновляет стиль тулбара в зависимости от темы"""
        if self.dark_mode:
            self.toolbar.setStyleSheet("""
                QFrame {
                    background-color: #2d2d2d;
                    border-radius: 8px;
                    border: 1px solid #404040;
                }
            """)
        else:
            self.toolbar.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border-radius: 8px;
                    border: 1px solid #e0e0e0;
                }
            """)
    
    def apply_theme(self):
        if self.dark_mode:
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #202020;
                }
                QLabel {
                    color: #ffffff;
                }
                QDialog {
                    background-color: #2d2d2d;
                    color: #ffffff;
                }
                QLineEdit, QTextEdit {
                    background-color: #2d2d2d;
                    color: #ffffff;
                    border: 1px solid #404040;
                    padding: 8px;
                    border-radius: 4px;
                }
                QListWidget {
                    background-color: #2d2d2d;
                    color: #ffffff;
                    border: 1px solid #404040;
                }
                QPushButton {
                    color: #ffffff;
                }
            """)
            
            self.class_card.setStyleSheet("""
                QFrame {
                    background-color: #2d2d2d;
                    border-radius: 8px;
                    border: 1px solid #404040;
                }
            """)
            
            self.result_card.setStyleSheet("""
                QFrame {
                    background-color: #1f1f1f;
                    border-radius: 8px;
                    border: 2px dashed #0078d4;
                }
            """)
            
            self.class_title.setStyleSheet("font-size: 18px; font-weight: 600; color: #ffffff;")
            self.class_info.setStyleSheet("font-size: 14px; color: #cccccc;")
            
            self.btn_select.setStyleSheet("""
                QPushButton {
                    background-color: #0078d4;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    font-size: 16px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #106ebe;
                }
                QPushButton:pressed {
                    background-color: #005a9e;
                }
            """)
            
            self.class_menu_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0078d4;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 0 20px;
                    font-weight: 500;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #106ebe;
                }
                QPushButton:pressed {
                    background-color: #005a9e;
                }
            """)
            
        else:
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #f3f3f3;
                }
                QLabel {
                    color: #1a1a1a;
                }
                QDialog {
                    background-color: white;
                    color: #1a1a1a;
                }
                QLineEdit, QTextEdit {
                    background-color: white;
                    color: #1a1a1a;
                    border: 1px solid #ccc;
                    padding: 8px;
                    border-radius: 4px;
                }
                QListWidget {
                    background-color: white;
                    color: #1a1a1a;
                    border: 1px solid #ccc;
                }
            """)
            
            self.class_card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border-radius: 8px;
                    border: 1px solid #e0e0e0;
                }
            """)
            
            self.result_card.setStyleSheet("""
                QFrame {
                    background-color: #fafafa;
                    border-radius: 8px;
                    border: 2px dashed #0078d4;
                }
            """)
            
            self.class_title.setStyleSheet("font-size: 18px; font-weight: 600; color: #1a1a1a;")
            self.class_info.setStyleSheet("font-size: 14px; color: #666666;")
            
            self.btn_select.setStyleSheet("""
                QPushButton {
                    background-color: #0078d4;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    font-size: 16px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #106ebe;
                }
                QPushButton:pressed {
                    background-color: #005a9e;
                }
            """)
            
            self.class_menu_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0078d4;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 0 20px;
                    font-weight: 500;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #106ebe;
                }
                QPushButton:pressed {
                    background-color: #005a9e;
                }
            """)
    
    def update_info(self):
        """Обновляет информацию о текущем классе"""
        info = self.controller.get_class_info()
        self.class_title.setText(f"Класс: {info['class_name']}")
        self.class_info.setText(f"Учеников: {info['students_count']} | Всего классов: {info['all_classes_count']}")
    
    def show_class_menu(self):
        """Показывает меню выбора класса"""
        menu = QMenu(self)
        
        # Добавляем существующие классы
        classes = self.controller.get_all_classes()
        current_class = self.controller.get_current_class()
        
        for class_name in classes:
            action = menu.addAction(class_name)
            action.setCheckable(True)
            action.setChecked(class_name == current_class)
            action.triggered.connect(lambda checked, c=class_name: self.handle_class_change(c))
        
        menu.addSeparator()
        
        # Добавляем действия управления
        menu.addAction("➕ Создать новый класс", self.handle_create_class)
        menu.addAction("✏️ Переименовать класс", self.handle_rename_class)
        menu.addAction("🗑️ Удалить класс", self.handle_delete_class)
        
        # Показываем меню
        pos = self.class_menu_btn.mapToGlobal(self.class_menu_btn.rect().bottomLeft())
        menu.exec(pos)
    
    def handle_class_change(self, class_name):
        """Обработка смены класса"""
        result = self.controller.change_class(class_name)
        if result["success"]:
            self.update_info()
            self.show_status_message(f"Выбран класс: {class_name}")
        else:
            QMessageBox.warning(self, "Ошибка", result["error"])
    
    def handle_create_class(self):
        """Создание нового класса"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Создать новый класс")
        dialog.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel("Введите название класса:")
        layout.addWidget(label)
        
        name_input = QLineEdit()
        name_input.setPlaceholderText("Например: 5Б")
        layout.addWidget(name_input)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        
        if dialog.exec():
            class_name = name_input.text().strip()
            if class_name:
                result = self.controller.add_class(class_name)
                if result["success"]:
                    self.update_info()
                    self.show_status_message(f"Класс '{class_name}' создан")
                else:
                    QMessageBox.warning(self, "Ошибка", result["error"])
    
    def handle_rename_class(self):
        """Переименование текущего класса"""
        current = self.controller.get_current_class()
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Переименовать класс")
        dialog.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel(f"Переименовать класс '{current}':")
        layout.addWidget(label)
        
        name_input = QLineEdit(current)
        layout.addWidget(name_input)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        
        if dialog.exec():
            new_name = name_input.text().strip()
            if new_name and new_name != current:
                result = self.controller.rename_class(current, new_name)
                if result["success"]:
                    self.update_info()
                    self.show_status_message(f"Класс переименован в '{new_name}'")
                else:
                    QMessageBox.warning(self, "Ошибка", result["error"])
    
    def handle_delete_class(self):
        """Удаление текущего класса"""
        current = self.controller.get_current_class()
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы уверены, что хотите удалить класс '{current}'?\n\n"
            f"Все ученики этого класса будут удалены безвозвратно!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = self.controller.remove_class(current)
            if result["success"]:
                self.update_info()
                self.show_status_message(f"Класс '{current}' удален")
            else:
                QMessageBox.warning(self, "Ошибка", result["error"])
    
    def handle_select_student(self):
        """Выбор случайного ученика"""
        result = self.controller.get_random_student()

        
        if result["success"]:
            student = result["student"]
            self.result_label.setText(f"🎉 {student['name']}")

            # Анимация
            self.animate_result()
            
            self.show_status_message(f"Выбран: {student['name']}")
        else:
            self.result_label.setText("❌ Нет учеников")
            QMessageBox.warning(self, "Ошибка", result["error"])
    
    def animate_result(self):
        """Анимация при выборе ученика"""
        from PyQt6.QtCore import QPropertyAnimation
        
        animation = QPropertyAnimation(self.result_label, b"styleSheet")
        animation.setDuration(1000)
        
        if self.dark_mode:
            start = "font-size: 24px; font-weight: 600; color: #ffffff;"
            end = "font-size: 24px; font-weight: 600; color: #4CAF50;"
        else:
            start = "font-size: 24px; font-weight: 600; color: #1a1a1a;"
            end = "font-size: 24px; font-weight: 600; color: #2E7D32;"
        
        animation.setKeyValueAt(0, start)
        animation.setKeyValueAt(0.3, end)
        animation.setKeyValueAt(0.6, start)
        animation.setKeyValueAt(1.0, end)
        
        animation.start()
    
    def handle_add_student(self):
        """Добавление ученика"""
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Добавить ученика")
        dialog.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel("Введите имя ученика:")
        layout.addWidget(label)
        
        name_input = QLineEdit()
        name_input.setPlaceholderText("Фамилия Имя")
        layout.addWidget(name_input)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        
        if dialog.exec():
            name = name_input.text().strip()
            if name:
                result = self.controller.add_student(name)
                if result["success"]:
                    self.update_info()
                    self.show_status_message(f"Ученик '{name}' добавлен")
                else:
                    QMessageBox.warning(self, "Ошибка", result["message"])

    def class_list_dialog(self):
        """Показывает список учеников с выделением создателя"""
        students = self.controller.get_all_students()

        dialog = QDialog(self)
        dialog.setWindowTitle(f"📋 Список учеников ({len(students)})")
        dialog.setFixedSize(450, 500)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        list_widget = QListWidget()

        for i, student in enumerate(students):
            item = QListWidgetItem(f"{i + 1}. {student}")

            # Проверяем, является ли ученик создателем
            if self.controller.get_student_color(student) == "#fc5c53":
                item.setForeground(QColor("#fc5c53"))
                item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
                item.setIcon(QIcon("👑"))  # Можно добавить иконку

            list_widget.addItem(item)

        list_widget.setStyleSheet("""
            QListWidget {
                font-size: 14px;
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
                margin: 2px;
            }
            QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
        """)

        layout.addWidget(list_widget)

        # Добавим подпись про создателя
        creator_label = QLabel(
            "👑 <span style='color: #fc5c53; font-weight: bold;'>Головин Максим</span> - создатель приложения")
        creator_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        creator_label.setStyleSheet("font-size: 12px; color: #666; margin-top: 10px;")
        layout.addWidget(creator_label)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.setLayout(layout)
        dialog.exec()

    def handle_remove_student(self):
        """Удаление ученика с проверкой на создателя"""
        students = self.controller.get_all_students()

        if not students:
            QMessageBox.warning(self, "Ошибка", "В классе нет учеников")
            return

        items = [f"{i + 1}. {student}" for i, student in enumerate(students)]

        item, ok = QInputDialog.getItem(
            self,
            "🗑️ Удалить ученика",
            "Выберите ученика для удаления:",
            items,
            0,
            False
        )

        if ok and item:
            index = items.index(item)
            student_name = students[index]

            # Проверяем, не пытаемся ли удалить создателя
            if self.controller.get_student_color(student_name) == "#fc5c53":
                QMessageBox.critical(
                    self,
                    "❌ Невозможно удалить!",
                    "Вы не можете удалить создателя приложения!\n\n"
                    "Головин Максим - автор этой программы."
                )
                return

            # Обычное подтверждение для остальных
            reply = QMessageBox.question(
                self,
                "Подтверждение",
                f"Удалить ученика '{student_name}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                result = self.controller.remove_student(index)
                if result["success"]:
                    self.update_info()
                    self.show_status_message(f"Ученик удален")
                else:
                    QMessageBox.warning(self, "Ошибка", result["message"])
    
    def handle_refresh_data(self):
        """Обновление данных"""
        result = self.controller.refresh_data()
        self.update_info()
        self.show_status_message(result["message"])
    
    def handle_save_data(self):
        """Сохранение данных"""
        result = self.controller.save_data()
        self.show_status_message(result["message"])
    
    def wheel_of_fortune_dialog(self):
        """Открывает диалог с колесом фортуны"""
        dialog = WheelDialog(self.controller, self)
        dialog.exec()
    
    def show_status_message(self, message, timeout=3000):
        """Показывает временное сообщение"""
        self.statusBar().showMessage(message, timeout)
    
    def closeEvent(self, event):
        """Обработка закрытия окна"""
        result = self.controller.save_data()
        if not result["success"]:
            QMessageBox.warning(self, "Ошибка", "Не удалось сохранить данные")
        event.accept()

    """Обработка проектора"""
    def open_projector_mode(self):
        self.hide()

        self.projector_window = ProjectorWindow(self.controller, self)
        self.projector_window.show()

    def closeEvent(self, event):
        if hasattr(self, 'projector_window'):
            self.projector_window.close()

        result = self.controller.save_data()
        if not result["success"]:
            QMessageBox.warning(self, "Ошибка!", "Не удалось сохранить данные!")
        event.accept()

    #====Обработчики рейтинга поведения====

    def handle_rate_behavior(self):
        """Оценка поведения ученика"""
        students = self.controller.get_all_students()

        if not students:
            QMessageBox.warning(self, "Ошибка", "В классе нет учеников")
            return

        # Диалог выбора ученика
        items = [f"{i + 1}. {student}" for i, student in enumerate(students)]

        item, ok = QInputDialog.getItem(
            self,
            "🎭 Оценить поведение",
            "Выберите ученика:",
            items,
            0,
            False
        )

        if ok and item:
            index = items.index(item)

            # Импортируем и показываем диалог оценки
            from .behavior_dialog import BehaviorRatingDialog
            dialog = BehaviorRatingDialog(self.controller, index, self)
            dialog.exec()

    def show_ranking(self):
        dialog = RankingWindow(self.controller, self)
        dialog.exec()