from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import random


class ProjectorWindow(QMainWindow):
    def __init__(self, api, parent=None):
        super().__init__(parent)
        self.controller = api
        self.parent_window = parent
        self.hide_timer = QTimer()
        self.hide_timer.timeout.connect(self.hide_controls)
        self.controls_visible = True
        self.auto_hide = True

        self.setup_ui()
        self.setup_shortcuts()

    def setup_ui(self):
        """Настройка интерфейса проектора"""
        self.setWindowTitle("🎓 Проектор - Случайный выбор ученика RSS")

        # Полноэкранный режим
        self.showFullScreen()

        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)

        # Основной layout
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(30)
        central.setLayout(layout)

        # 1. Заголовок класса
        self.class_label = QLabel()
        self.class_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.class_label.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-weight: bold;
                color: #4a5568;
                padding: 15px;
                border-bottom: 3px solid #4299e1;
            }
        """)
        layout.addWidget(self.class_label)

        # 2. Основной результат (ОЧЕНЬ БОЛЬШОЙ)
        self.result_label = QLabel("Готов к выбору")
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setStyleSheet("""
            QLabel {
                font-size: 80px;
                font-weight: 900;
                color: #2d3748;
                padding: 40px;
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 20px;
                border: 4px dashed #4299e1;
            }
        """)
        layout.addWidget(self.result_label, 1)  # Растягиваем

        # 3. Панель управления (будет скрываться)
        self.control_panel = QFrame()
        self.control_panel.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 15px;
                border: 2px solid #cbd5e0;
                padding: 20px;
            }
        """)

        control_layout = QHBoxLayout()
        control_layout.setSpacing(20)

        # Кнопки управления
        buttons = [
            ("🎲 Выбрать случайного", self.select_random, "#4299e1"),
            ("⏭️ Следующий", self.select_next, "#48bb78"),
            ("🎡 Колесо фортуны", self.open_wheel, "#9f7aea"),
            ("📊 Статистика", self.show_stats, "#ed8936"),
            ("❌ Выйти", self.close, "#f56565"),
        ]

        for text, handler, color in buttons:
            btn = QPushButton(text)
            btn.setFixedHeight(60)
            btn.clicked.connect(handler)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    border: none;
                    border-radius: 10px;
                    font-size: 16px;
                    font-weight: bold;
                    padding: 0 20px;
                    min-width: 180px;
                }}
                QPushButton:hover {{
                    background-color: {self.darken_color(color)};
                }}
                QPushButton:pressed {{
                    padding: 2px 18px 0 22px;
                }}
            """)
            control_layout.addWidget(btn)

        self.control_panel.setLayout(control_layout)
        layout.addWidget(self.control_panel)

        # 4. Информационная панель
        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                color: #718096;
                padding: 10px;
                font-style: italic;
            }
        """)
        layout.addWidget(self.info_label)

        # Обновляем информацию
        self.update_display()

    def darken_color(self, hex_color):
        """Затемняет цвет для эффекта hover"""
        colors = {
            "#4299e1": "#3182ce",
            "#48bb78": "#38a169",
            "#9f7aea": "#805ad5",
            "#ed8936": "#dd6b20",
            "#f56565": "#e53e3e",
        }
        return colors.get(hex_color, hex_color)

    def setup_shortcuts(self):
        """Настройка горячих клавиш"""
        # Пробел - случайный выбор
        QShortcut(QKeySequence("Space"), self, self.select_random)

        # Enter - следующий
        QShortcut(QKeySequence("Return"), self, self.select_next)

        # Esc - выход
        QShortcut(QKeySequence("Escape"), self, self.close)

        # H - скрыть/показать управление
        QShortcut(QKeySequence("H"), self, self.toggle_controls)

        # R - обновить
        QShortcut(QKeySequence("R"), self, self.update_display)

    def update_display(self):
        """Обновляет отображение информации"""
        info = self.controller.get_class_info()
        students = self.controller.get_all_students()

        # Проверяем, есть ли создатель в классе
        creator_in_class = any(
            self.controller.get_student_color(student) == "#fc5c53"
            for student in students
        )

        creator_text = " | 👑 Создатель: Головин Максим" if creator_in_class else ""

        self.class_label.setText(
            f"🎓 Класс: {info['class_name']} | "
            f"👥 Учеников: {info['students_count']}{creator_text}"
        )

        self.info_label.setText(
            f"🕐 Последнее обновление: {info['last_updated']} | "
            f"🎯 Горячие клавиши: Пробел - выбор, Enter - следующий, Esc - выход"
        )

        # Если есть последний выбранный - показываем его
        if hasattr(self.parent_window, 'last_selected_student'):
            last_student = getattr(self.parent_window, 'last_selected_student', None)
            if last_student:
                self.result_label.setText(f"🎉 {last_student}")
                self.animate_result()

    def select_random(self):
        """Выбор случайного ученика"""
        result = self.controller.get_random_student()

        if result["success"]:
            student = result["student"]["name"]

            # Проверяем, является ли создателем
            is_creator = self.controller.get_student_color(student) == "#fc5c53"

            # Сохраняем в родительском окне
            if self.parent_window:
                self.parent_window.last_selected_student = student

            # Показываем результат с разным цветом
            if is_creator:
                self.result_label.setText(f"👑 {student}")
                self.result_label.setStyleSheet("""
                    QLabel {
                        font-size: 80px;
                        font-weight: 900;
                        color: #fc5c53;
                        padding: 40px;
                        background-color: rgba(252, 92, 83, 0.1);
                        border-radius: 20px;
                        border: 4px dashed #fc5c53;
                    }
                """)
            else:
                self.result_label.setText(f"🎉 {student}")
                self.result_label.setStyleSheet("""
                    QLabel {
                        font-size: 80px;
                        font-weight: 900;
                        color: #2d3748;
                        padding: 40px;
                        background-color: rgba(255, 255, 255, 0.1);
                        border-radius: 20px;
                        border: 4px dashed #4299e1;
                    }
                """)

            # Анимация
            self.animate_result()

            # Обновляем информацию
            self.update_display()

            # Запускаем таймер скрытия
            if self.auto_hide:
                self.hide_timer.start(5000)  # Скрыть через 5 секунд
        else:
            self.result_label.setText("❌ Нет учеников")
            self.result_label.setStyleSheet("""
                QLabel {
                    font-size: 80px;
                    font-weight: 900;
                    color: #e53e3e;
                    padding: 40px;
                    background-color: rgba(255, 255, 255, 0.1);
                    border-radius: 20px;
                    border: 4px dashed #f56565;
                }
            """)

    def select_next(self):
        """Выбор следующего ученика (по очереди)"""
        students = self.controller.get_all_students()

        if not students:
            self.result_label.setText("❌ Нет учеников")
            return

        # Получаем историю вызовов
        history = getattr(self.parent_window, 'selection_history', [])

        # Если история пустая или все уже вызваны
        if not history or len(history) >= len(students):
            # Начинаем заново
            history = []
            next_student = students[0]
        else:
            # Ищем кого еще не вызывали
            for student in students:
                if student not in history:
                    next_student = student
                    break

        # Добавляем в историю
        history.append(next_student)
        if self.parent_window:
            self.parent_window.selection_history = history
            self.parent_window.last_selected_student = next_student

        # Показываем результат
        self.result_label.setText(f"🎯 {next_student}")
        self.animate_result()

        # Информация о прогрессе
        progress = len(history) / len(students) * 100
        self.info_label.setText(
            f"📊 Прогресс: {len(history)}/{len(students)} ({progress:.0f}%) | "
            f"Осталось: {len(students) - len(history)}"
        )

    def animate_result(self):
        """Анимация выбора"""
        # Пульсация
        self.result_label.setStyleSheet("""
            QLabel {
                font-size: 80px;
                font-weight: 900;
                color: #2d3748;
                padding: 40px;
                background-color: rgba(66, 153, 225, 0.1);
                border-radius: 20px;
                border: 4px solid #4299e1;
                animation: pulse 2s infinite;
            }
        """)

        # Простая анимация через таймер
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animation_step)
        self.animation_step_count = 0
        self.animation_timer.start(100)

    def animation_step(self):
        """Шаг анимации"""
        self.animation_step_count += 1

        if self.animation_step_count >= 10:  # 10 шагов = 1 секунда
            self.animation_timer.stop()
            self.result_label.setStyleSheet("""
                QLabel {
                    font-size: 80px;
                    font-weight: 900;
                    color: #2d3748;
                    padding: 40px;
                    background-color: rgba(255, 255, 255, 0.1);
                    border-radius: 20px;
                    border: 4px dashed #4299e1;
                }
            """)
        else:
            # Меняем цвет
            colors = ["#4299e1", "#48bb78", "#ed8936", "#9f7aea"]
            color = colors[self.animation_step_count % len(colors)]

            self.result_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 80px;
                    font-weight: 900;
                    color: {color};
                    padding: 40px;
                    background-color: rgba(255, 255, 255, 0.1);
                    border-radius: 20px;
                    border: 4px solid {color};
                }}
            """)

    def open_wheel(self):
        """Открывает колесо фортуны"""
        from .projector_wheel import ProjectorWheelDialog
        dialog = ProjectorWheelDialog(self.controller, self)
        dialog.exec()

        # После закрытия колеса обновляем отображение
        self.update_display()

    def show_stats(self):
        """Показывает статистику"""
        students = self.controller.get_all_students()

        if not students:
            QMessageBox.information(self, "Статистика", "Нет данных для отображения")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("📊 Статистика вызовов")
        dialog.setFixedSize(600, 400)

        layout = QVBoxLayout()

        # Таблица статистики
        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Ученик", "Вызовов", "Процент"])
        table.setRowCount(len(students))

        history = getattr(self.parent_window, 'selection_history', [])
        total_calls = len(history)

        for i, student in enumerate(students):
            calls = history.count(student)
            percentage = (calls / total_calls * 100) if total_calls > 0 else 0

            table.setItem(i, 0, QTableWidgetItem(student))
            table.setItem(i, 1, QTableWidgetItem(str(calls)))
            table.setItem(i, 2, QTableWidgetItem(f"{percentage:.1f}%"))

        table.resizeColumnsToContents()
        layout.addWidget(table)

        # Информация
        info = QLabel(
            f"📈 Всего вызовов: {total_calls} | "
            f"👥 Всего учеников: {len(students)} | "
            f"📅 Среднее: {(total_calls / len(students)):.1f} на ученика"
        )
        layout.addWidget(info)

        dialog.setLayout(layout)
        dialog.exec()

    def toggle_controls(self):
        """Скрыть/показать панель управления"""
        self.controls_visible = not self.controls_visible
        self.control_panel.setVisible(self.controls_visible)

        if self.controls_visible:
            self.info_label.setText("Панель управления видна")
        else:
            self.info_label.setText("Панель управления скрыта (H - показать)")

    def hide_controls(self):
        """Автоматическое скрытие панели управления"""
        if self.auto_hide and self.controls_visible:
            self.control_panel.hide()
            self.controls_visible = False
            self.hide_timer.stop()

    def closeEvent(self, event):
        """Обработка закрытия окна"""
        self.hide_timer.stop()
        if self.parent_window:
            # Включаем обратно основное окно
            self.parent_window.show()
            self.parent_window.activateWindow()
        event.accept()