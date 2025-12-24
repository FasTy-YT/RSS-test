from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


class BehaviorRatingDialog(QDialog):
    def __init__(self, api, student_index, parent=None):
        super().__init__(parent)
        self.api = api
        self.student_index = student_index
        self.student_name = api.get_all_students()[student_index]
        self.selected_score = None  # Храним выбранную оценку
        self.selected_description = ""

        self.setWindowTitle(f"🎭 Оценка поведения")
        self.setFixedSize(500, 500)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        self.init_ui()

    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # 1. Заголовок
        title = QLabel("Оценить поведение ученика:")
        title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                margin-bottom: 5px;
            }
        """)
        layout.addWidget(title)

        # 2. Имя ученика (выделенный блок)
        name_frame = QFrame()
        name_frame.setStyleSheet("""
            QFrame {
                background-color: #3498db;
                border-radius: 10px;
                padding: 2px;
            }
        """)

        name_inner = QFrame()
        name_inner.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 15px;
            }
        """)

        name_layout = QVBoxLayout()
        name_label = QLabel(self.student_name)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setStyleSheet("""
            QLabel {
                font-size: 22px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        name_layout.addWidget(name_label)
        name_inner.setLayout(name_layout)

        frame_layout = QVBoxLayout()
        frame_layout.setContentsMargins(2, 2, 2, 2)
        frame_layout.addWidget(name_inner)
        name_frame.setLayout(frame_layout)

        layout.addWidget(name_frame)

        # 3. Текущий рейтинг (если есть)
        self.create_current_rating_section(layout)

        # 4. Варианты оценки
        self.create_rating_options(layout)

        # 5. Комментарий
        self.create_comment_section(layout)

        # 6. Кнопки действий
        self.create_action_buttons(layout)

        self.setLayout(layout)

    def create_current_rating_section(self, layout):
        """Создает секцию с текущим рейтингом"""
        stats = self.api.get_student_behavior_stats(self.student_index)

        if stats["success"]:
            current_score = stats["stats"]["behavior_score"]
            current_level = stats["stats"]["behavior_level"]

            rating_frame = QFrame()
            rating_frame.setStyleSheet("""
                QFrame {
                    background-color: #f8f9fa;
                    border-radius: 8px;
                    padding: 12px;
                    border: 1px solid #dee2e6;
                }
            """)

            rating_layout = QHBoxLayout()

            # Иконка уровня
            level_icon = QLabel(self.get_level_emoji(current_level))
            level_icon.setStyleSheet("font-size: 24px;")

            # Текст с рейтингом
            text_widget = QWidget()
            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)

            score_label = QLabel(f"Текущий рейтинг: {current_score} баллов")
            score_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #2c3e50;")

            level_label = QLabel(current_level)
            level_label.setStyleSheet("font-size: 13px; color: #e67e22; font-weight: bold;")

            text_layout.addWidget(score_label)
            text_layout.addWidget(level_label)
            text_widget.setLayout(text_layout)

            rating_layout.addWidget(level_icon)
            rating_layout.addWidget(text_widget)
            rating_layout.addStretch()

            rating_frame.setLayout(rating_layout)
            layout.addWidget(rating_frame)

    def get_level_emoji(self, level_text):
        """Возвращает эмодзи для уровня"""
        emoji_map = {
            "⭐ Суперзвезда": "⭐",
            "🥇 Лидер": "🥇",
            "🥈 Активный": "🥈",
            "🥉 Старательный": "🥉",
            "📚 Новичок": "📚",
            "⚠️ Требует внимания": "⚠️"
        }
        return emoji_map.get(level_text, "🎯")

    def create_rating_options(self, layout):
        """Создает кнопки с вариантами оценки"""
        options_label = QLabel("Выберите оценку поведения:")
        options_label.setStyleSheet("font-size: 14px; color: #7f8c8d; margin-top: 10px;")
        layout.addWidget(options_label)

        # Варианты оценок: (эмодзи, текст, описание, баллы, цвет)
        self.rating_options = [
            ("⭐", "Отлично", "+5 баллов", "Выдающийся ответ, активность", 5, "#27ae60"),
            ("👍", "Хорошо", "+3 балла", "Хорошая работа на уроке", 3, "#2ecc71"),
            ("😐", "Нейтрально", "0 баллов", "Обычное поведение", 0, "#95a5a6"),
            ("⚠️", "Замечание", "-2 балла", "Небольшое нарушение", -2, "#f39c12"),
            ("❌", "Выговор", "-5 баллов", "Серьезное нарушение", -5, "#e74c3c")
        ]

        self.rating_buttons = []

        for emoji, title, points, description, score, color in self.rating_options:
            btn = self.create_rating_button(emoji, title, points, description, score, color)
            self.rating_buttons.append(btn)
            layout.addWidget(btn)

    def create_rating_button(self, emoji, title, points, description, score, color):
        """Создает кнопку оценки"""
        btn = QPushButton()
        btn.setFixedHeight(65)
        btn.setProperty("score", score)
        btn.setProperty("description", f"{title}: {description}")

        # Создаем виджет с вертикальным layout для текста
        text_widget = QWidget()
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        text_layout.setContentsMargins(10, 5, 10, 5)

        # Первая строка: эмодзи + название + баллы
        first_line = QHBoxLayout()

        # Эмодзи (крупный)
        emoji_label = QLabel(emoji)
        emoji_label.setStyleSheet("font-size: 24px;")
        emoji_label.setFixedWidth(30)

        # Название (жирное)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")

        # Баллы (справа)
        points_label = QLabel(points)
        points_label.setStyleSheet("font-size: 14px; font-weight: bold; color: white;")
        points_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        first_line.addWidget(emoji_label)
        first_line.addWidget(title_label)
        first_line.addStretch()
        first_line.addWidget(points_label)

        # Вторая строка: описание
        desc_label = QLabel(description)
        desc_label.setStyleSheet("font-size: 12px; color: rgba(255,255,255,0.9);")
        desc_label.setWordWrap(True)

        # Добавляем в вертикальный layout
        text_layout.addLayout(first_line)
        text_layout.addWidget(desc_label)

        text_widget.setLayout(text_layout)

        # Размещаем text_widget в кнопке
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.addWidget(text_widget)
        btn.setLayout(btn_layout)

        # Базовый стиль
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border: 2px solid {color};
                border-radius: 8px;
                text-align: left;
                padding: 0px;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color)};
                border-color: {self.darken_color(color)};
            }}
        """)

        btn.clicked.connect(lambda checked, s=score, d=f"{title}: {description}":
                            self.on_rating_selected(s, d, btn))

        return btn

    def darken_color(self, hex_color):
        """Затемняет цвет для эффекта hover"""
        # Простая реализация - делаем цвет на 20% темнее
        color_map = {
            "#27ae60": "#219653",
            "#2ecc71": "#27ae60",
            "#95a5a6": "#7f8c8d",
            "#f39c12": "#d68910",
            "#e74c3c": "#c0392b"
        }
        return color_map.get(hex_color, hex_color)

    def on_rating_selected(self, score, description, button):
        """Обработка выбора оценки"""
        self.selected_score = score
        self.selected_description = description

        # Сбрасываем выделение у всех кнопок
        for btn in self.rating_buttons:
            current_style = btn.styleSheet()
            # Убираем бордер выделения если есть
            if "border: 3px solid #3498db" in current_style:
                btn.setStyleSheet(current_style.replace("border: 3px solid #3498db;", ""))

        # Добавляем выделение выбранной кнопке
        new_style = button.styleSheet() + "border: 3px solid #3498db;"
        button.setStyleSheet(new_style)

    def create_comment_section(self, layout):
        """Создает поле для комментария"""
        comment_label = QLabel("Комментарий (необязательно):")
        comment_label.setStyleSheet("font-size: 14px; color: #7f8c8d; margin-top: 15px;")
        layout.addWidget(comment_label)

        self.comment_input = QTextEdit()
        self.comment_input.setMaximumHeight(70)
        self.comment_input.setPlaceholderText("Напишите подробнее о причине оценки...")
        self.comment_input.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        layout.addWidget(self.comment_input)

    def create_action_buttons(self, layout):
        """Создает кнопки подтверждения/отмены"""
        button_frame = QFrame()
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # Кнопка отмены
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setFixedHeight(40)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 500;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        cancel_btn.clicked.connect(self.reject)

        # Кнопка подтверждения
        self.confirm_btn = QPushButton("Подтвердить оценку")
        self.confirm_btn.setFixedHeight(45)
        self.confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                font-weight: bold;
                padding: 0 25px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
                color: #7f8c8d;
            }
        """)
        self.confirm_btn.clicked.connect(self.accept_rating)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(self.confirm_btn)

        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

    def accept_rating(self):
        """Применяет выбранную оценку"""
        if self.selected_score is None:
            QMessageBox.warning(self, "Не выбрана оценка",
                                "Пожалуйста, выберите одну из оценок поведения!")
            return

        # Формируем полную причину
        reason = self.selected_description
        comment = self.comment_input.toPlainText().strip()

        if comment:
            reason = f"{reason}\nКомментарий: {comment}"

        # Отправляем оценку через API
        result = self.api.rate_behavior(self.student_index, self.selected_score, reason)

        if result["success"]:
            # Показываем уведомление об успехе
            success_msg = QMessageBox(self)
            success_msg.setWindowTitle("✅ Оценка сохранена")
            success_msg.setText(f"{result['message']}")
            success_msg.setInformativeText(
                f"Новый рейтинг: {result['new_score']} баллов\n"
                f"Уровень: {result['new_level']}"
            )
            success_msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            success_msg.setIcon(QMessageBox.Icon.Information)
            success_msg.exec()

            self.accept()
        else:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось сохранить оценку:\n{result['error']}")

    def keyPressEvent(self, event):
        """Обработка горячих клавиш"""
        if event.key() == Qt.Key.Key_Escape:
            self.reject()
        elif event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            self.accept_rating()
        else:
            super().keyPressEvent(event)