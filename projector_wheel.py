from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import random
import math


class ProjectorWheelDialog(QDialog):
    def __init__(self, api, parent=None):
        super().__init__(parent)
        self.controller = api
        self.parent_window = parent

        # Полноэкранный режим
        self.showFullScreen()

        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animate_spin)
        self.is_spinning = False
        self.angle = 0
        self.speed = 0
        self.target_angle = 0
        self.winner_index = -1
        self.spin_duration = 0
        self.current_time = 0

        self.init_ui()
        self.setup_shortcuts()

    def init_ui(self):
        """Настройка интерфейса колеса для проектора"""
        self.setStyleSheet("""
            QDialog {
                background-color: #1a202c;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)
        self.setLayout(main_layout)

        # Заголовок
        title_label = QLabel("🎡 КОЛЕСО ФОРТУНЫ")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 48px;
            font-weight: 900;
            color: #9f7aea;
            margin: 20px;
            text-shadow: 3px 3px 6px rgba(0,0,0,0.5);
        """)
        main_layout.addWidget(title_label)

        # Информация о классе
        class_info = self.controller.get_class_info()
        info_label = QLabel(
            f"🎓 Класс: {class_info['class_name']} | "
            f"👥 Учеников: {class_info['students_count']}"
        )
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("""
            font-size: 24px;
            color: #cbd5e0;
            margin-bottom: 20px;
        """)
        main_layout.addWidget(info_label)

        # Контейнер для колеса
        wheel_container = QWidget()
        wheel_container_layout = QVBoxLayout()
        wheel_container.setLayout(wheel_container_layout)

        # Колесо (будет рисоваться)
        self.wheel_canvas = ProjectorWheelCanvas(self)
        wheel_container_layout.addWidget(self.wheel_canvas)

        main_layout.addWidget(wheel_container, 1)  # Растягиваем

        #Кнопка вращения
        self.spin_button = QPushButton()
        self.spin_button.setText("🎲 ВРАЩАТЬ КОЛЕСО")
        self.spin_button.setFixedHeight(100)  # Увеличил высоту
        self.spin_button.setMinimumWidth(400)  # Минимальная ширина

        # Простой и надежный стиль
        self.spin_button.setStyleSheet("""
            QPushButton {
                background-color: #9f7aea;
                color: white;
                border: none;
                border-radius: 20px;
                font-size: 32px;
                font-weight: bold;
                padding: 20px 40px;
                margin: 20px;
                min-width: 400px;
                min-height: 100px;
            }
            QPushButton:hover {
                background-color: #805ad5;
            }
            QPushButton:disabled {
                background-color: #4a5568;
                color: #a0aec0;
            }
        """)

        # Устанавливаем шрифт отдельно
        font = QFont()
        font.setPointSize(24)  # 24pt = примерно 32px
        font.setBold(True)
        self.spin_button.setFont(font)

        self.spin_button.clicked.connect(self.start_spin)

        # Центрируем кнопку
        button_container = QWidget()
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.spin_button)
        button_layout.addStretch()
        button_container.setLayout(button_layout)

        main_layout.addWidget(button_container)

        # Статус
        self.status_label = QLabel("Готово к вращению")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            font-size: 22px;
            color: #a0aec0;
            margin: 10px;
        """)
        main_layout.addWidget(self.status_label)

        # Горячие клавиши
        shortcuts_label = QLabel(
            "🔥 Горячие клавиши: ПРОБЕЛ - вращать, ESC - выйти, R - сбросить"
        )
        shortcuts_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        shortcuts_label.setStyleSheet("""
            font-size: 18px;
            color: #718096;
            font-style: italic;
            margin-top: 10px;
        """)
        main_layout.addWidget(shortcuts_label)

    def setup_shortcuts(self):
        """Настройка горячих клавиш"""
        # Пробел - вращать
        QShortcut(QKeySequence("Space"), self, self.start_spin)

        # Esc - выход
        QShortcut(QKeySequence("Escape"), self, self.close)

        # R - сброс
        QShortcut(QKeySequence("R"), self, self.reset_wheel)

    def reset_wheel(self):
        """Сброс колеса в начальное состояние"""
        if self.is_spinning:
            self.animation_timer.stop()
            self.is_spinning = False

        self.angle = 0
        self.winner_index = -1
        self.spin_button.setEnabled(True)
        self.status_label.setText("Готово к вращению")
        self.status_label.setStyleSheet("font-size: 22px; color: #a0aec0;")
        self.wheel_canvas.update()

    def update_status(self, message, color="#a0aec0"):
        """Обновляет статусную строку"""
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"font-size: 22px; color: {color};")

    def start_spin(self):
        """Начинает вращение колеса"""
        if self.is_spinning:
            return

        students = self.controller.get_all_students()
        if len(students) < 2:
            self.update_status("⚠️ Добавьте хотя бы 2 ученика!", "#fc8181")
            return

        # Случайно выбираем победителя
        self.winner_index = random.randint(0, len(students) - 1)

        # Вычисляем угол для победителя
        segment_angle = 360 / len(students)
        target_offset = (self.winner_index * segment_angle) + (segment_angle / 2) + 270

        # Несколько полных оборотов + смещение к победителю
        full_turns = random.randint(5, 8)
        self.target_angle = full_turns * 360 + target_offset

        # Начинаем анимацию
        self.is_spinning = True
        self.spin_button.setEnabled(False)
        self.update_status("🌀 Колесо вращается...", "#63b3ed")
        self.speed = 20
        self.current_time = 0
        self.spin_duration = 4000

        self.animation_timer.start(16)

    def animate_spin(self):
        """Анимация вращения колеса"""
        self.current_time += 16

        if self.current_time >= self.spin_duration:
            # Завершаем вращение
            self.angle = self.target_angle % 360
            self.wheel_canvas.update()

            self.animation_timer.stop()
            self.is_spinning = False
            self.spin_button.setEnabled(True)

            # Показываем победителя
            students = self.controller.get_all_students()
            if students and 0 <= self.winner_index < len(students):
                winner = students[self.winner_index]
                self.update_status(f"💀 Идет к доске: {winner}", "#68d391")

                # Анимация в основном окне проектора
                if self.parent_window:
                    self.parent_window.result_label.setText(f"💀 {winner}")
                    self.parent_window.animate_result()

                # Показываем окно победителя
                self.show_winner_dialog(winner, len(students))

            return

        # Замедляем вращение
        progress = self.current_time / self.spin_duration

        if progress < 0.3:
            self.speed = min(25, self.speed + 0.1)
        elif progress < 0.7:
            self.speed = max(15, self.speed - 0.05)
        else:
            self.speed = max(0.5, self.speed * 0.95)

        # Обновляем статус
        if progress > 0.8:
            self.update_status("⏳ Замедление...", "#f6ad55")

        # Поворачиваем колесо
        self.angle = (self.angle + self.speed) % 360
        self.wheel_canvas.update()

    def show_winner_dialog(self, winner_name, total_students):
        """Показывает окно победителя для проектора"""
        dialog = ProjectorWinnerDialog(winner_name, self.winner_index, total_students, self)
        dialog.exec()

    def closeEvent(self, event):
        """Обработка закрытия окна"""
        if self.is_spinning:
            self.animation_timer.stop()
        event.accept()


class ProjectorWheelCanvas(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent_wheel = parent
        self.setMinimumSize(600, 600)

    def sizeHint(self):
        """Рекомендуемый размер для виджета"""
        return QSize(800, 800)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Центр и радиус колеса (адаптивно под размер виджета)
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(center_x, center_y) - 50  # Отступ от краев

        # Получаем текущих учеников
        students = self.parent_wheel.controller.get_all_students()

        if not students:
            # Рисуем пустое колесо
            painter.setPen(QPen(QColor("#4a5568"), 5))
            painter.setBrush(QBrush(QColor("#2d3748")))
            painter.drawEllipse(center_x - radius, center_y - radius,
                                radius * 2, radius * 2)

            painter.setPen(QColor("#cbd5e0"))
            painter.setFont(QFont("Arial", 32, QFont.Weight.Bold))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                             "Добавьте учеников")
            return

        # Цвета для сегментов (яркие для проектора)
        colors = [
            QColor("#f56565"), QColor("#48bb78"), QColor("#ed8936"),
            QColor("#4299e1"), QColor("#9f7aea"), QColor("#ed64a6"),
            QColor("#38b2ac"), QColor("#ecc94b"), QColor("#667eea"),
            QColor("#f6ad55"), QColor("#68d391"), QColor("#d53f8c")
        ]

        # Угол каждого сегмента
        segment_angle = 360 / len(students)

        # Сохраняем состояние
        painter.save()

        # Применяем вращение
        painter.translate(center_x, center_y)
        painter.rotate(self.parent_wheel.angle)
        painter.translate(-center_x, -center_y)

        # Рисуем сегменты
        for i in range(len(students)):
            color = colors[i % len(colors)]

            # Сегмент
            painter.setPen(QPen(QColor("#ffffff"), 4))
            painter.setBrush(QBrush(color))

            start_angle = i * segment_angle
            painter.drawPie(center_x - radius, center_y - radius,
                            radius * 2, radius * 2,
                            int(start_angle * 16), int(segment_angle * 16))

            # Разделительные линии
            painter.setPen(QPen(QColor("#ffffff"), 6))
            angle_rad = math.radians(start_angle)
            x1 = center_x + radius * math.cos(angle_rad)
            y1 = center_y + radius * math.sin(angle_rad)
            painter.drawLine(center_x, center_y, int(x1), int(y1))

        # Восстанавливаем состояние для текста
        painter.restore()
        painter.save()
        painter.translate(center_x, center_y)
        painter.rotate(self.parent_wheel.angle)

        # Размер шрифта адаптируется под количество учеников
        base_font_size = 20
        if len(students) <= 8:
            font_size = 18
        elif len(students) <= 15:
            font_size = 14
        else:
            font_size = 10

        # Рисуем текст на каждом сегменте
        for i, student in enumerate(students):
            painter.save()

            # Поворачиваем к центру сегмента
            text_angle = i * segment_angle + segment_angle / 2
            painter.rotate(text_angle)

            # Укорачиваем имена для лучшего отображения
            name = student
            if len(name) > 10:
                parts = name.split()
                if len(parts) >= 2:
                    name = f"{parts[0][:4]}. {parts[1][:6]}"
                else:
                    name = name[:8] + ".."

            # Текст ученика
            painter.setPen(QColor("#ffffff"))
            painter.setFont(QFont("Arial", font_size, QFont.Weight.Bold))
            text_width = painter.fontMetrics().horizontalAdvance(name)

            # Рисуем на правильном расстоянии
            text_radius = radius * 0.7
            text_x = text_radius - text_width / 2
            text_y = 8  # Смещение по вертикали

            # Тень для лучшей читаемости
            painter.setPen(QColor("#000000"))
            painter.drawText(int(text_x + 2), int(text_y + 2), name)

            painter.setPen(QColor("#ffffff"))
            painter.drawText(int(text_x), int(text_y), name)

            painter.restore()

        painter.restore()

        # Стрелка указатель (крупная и яркая)
        arrow_size = 40
        painter.setPen(QPen(QColor("#fc8181"), 6))
        painter.setBrush(QBrush(QColor("#fc8181")))

        arrow_points = [
            QPoint(center_x - arrow_size, 30),
            QPoint(center_x + arrow_size, 30),
            QPoint(center_x, 30 + int(arrow_size * 1.8))
        ]
        painter.drawPolygon(QPolygonF([QPointF(p) for p in arrow_points]))

        # Центр колеса (декоративный)
        painter.setPen(QPen(QColor("#2d3748"), 6))
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawEllipse(center_x - 25, center_y - 25, 50, 50)

        # Декоративный круг в центре
        painter.setPen(QPen(QColor("#9f7aea"), 4))
        painter.setBrush(QBrush(QColor("#9f7aea")))
        painter.drawEllipse(center_x - 15, center_y - 15, 30, 30)

        # Декоративное кольцо вокруг колеса
        painter.setPen(QPen(QColor("#4fd1c7"), 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center_x - radius - 10, center_y - radius - 10,
                            (radius + 10) * 2, (radius + 10) * 2)


class ProjectorWinnerDialog(QDialog):
    def __init__(self, winner_name, winner_index, total_students, parent=None):
        super().__init__(parent)
        self.winner_name = winner_name
        self.winner_index = winner_index
        self.total_students = total_students
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("""
            QDialog {
                background-color: rgba(26, 32, 44, 0.98);
                border: 5px solid #9f7aea;
                border-radius: 25px;
            }
        """)

        # Адаптивный размер
        screen = QApplication.primaryScreen().availableGeometry()
        self.setFixedSize(min(900, screen.width() - 100), min(650, screen.height() - 100))

        self.init_ui()
        self.center_on_screen()
        self.fade_in()

    def center_on_screen(self):
        """Центрирует окно на экране"""
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 2
        )

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 40, 40, 40)

        # Заголовок
        title = QLabel("💀 К доске пойдет... 💀")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 48px;
                font-weight: 900;
                color: #9f7aea;
                text-shadow: 3px 3px 6px rgba(0,0,0,0.5);
                padding: 10px;
                margin-bottom: 20px;
            }
        """)
        layout.addWidget(title)

        # Контейнер для имени победителя с фиксированной высотой
        winner_container = QFrame()
        winner_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f56565, stop:0.5 #ed8936, stop:1 #ecc94b);
                border-radius: 20px;
                padding: 20px;
                margin: 10px;
            }
        """)
        winner_container.setFixedHeight(180)  # Фиксированная высота

        winner_layout = QVBoxLayout()
        winner_container.setLayout(winner_layout)

        # Имя победителя с использованием QTextEdit для надежного переноса
        winner_text = QTextEdit()
        winner_text.setReadOnly(True)
        winner_text.setPlainText(self.winner_name)
        winner_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        winner_text.setFrameStyle(QFrame.Shape.NoFrame)

        # Настройка шрифта
        font = QFont("Arial")
        font.setBold(True)

        # Адаптивный размер шрифта
        name_length = len(self.winner_name)
        if name_length <= 15:
            font_size = 56
        elif name_length <= 25:
            font_size = 42
        elif name_length <= 35:
            font_size = 32
        else:
            font_size = 28

        font.setPixelSize(font_size)
        winner_text.setFont(font)

        # Стилизация
        winner_text.setStyleSheet("""
            QTextEdit {
                background: transparent;
                color: white;
                border: none;
                padding: 0px;
                margin: 0px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
        """)

        # Отключаем прокрутку если текст помещается
        winner_text.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        winner_text.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Вычисляем, нужна ли прокрутка
        doc = winner_text.document()
        doc.setTextWidth(winner_text.viewport().width())
        if doc.size().height() > winner_text.height():
            winner_text.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        winner_layout.addWidget(winner_text)
        layout.addWidget(winner_container, 1)  # Растягиваем

        # Информация о секторе
        info_frame = QFrame()
        info_layout = QVBoxLayout()
        info_layout.setSpacing(10)

        sector_label = QLabel(f"Сектор №{self.winner_index + 1} из {self.total_students}")
        sector_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sector_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: 600;
                color: #cbd5e0;
                margin: 5px;
            }
        """)

        # Декоративная линия
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("""
            QFrame {
                background-color: #4a5568;
                height: 2px;
                margin: 10px 80px;
            }
        """)

        congrats_label = QLabel("Поздравляем! Вы идете к доске!")
        congrats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        congrats_label.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-style: italic;
                color: #68d391;
                padding: 5px;
            }
        """)

        info_layout.addWidget(sector_label)
        info_layout.addWidget(line)
        info_layout.addWidget(congrats_label)
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)

        # Кнопка закрытия
        close_button = QPushButton("✕ ЗАКРЫТЬ (ESC)")
        close_button.setFixedHeight(70)
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #9f7aea;
                color: white;
                border: none;
                border-radius: 15px;
                font-size: 24px;
                font-weight: bold;
                padding: 15px;
                margin-top: 20px;
            }
            QPushButton:hover {
                background-color: #805ad5;
            }
            QPushButton:pressed {
                background-color: #6b46c1;
            }
        """)
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)

        # Горячая клавиша
        QShortcut(QKeySequence("Escape"), self, self.accept)
        QShortcut(QKeySequence("Space"), self, self.accept)
        QShortcut(QKeySequence("Enter"), self, self.accept)

        self.setLayout(layout)

        # Таймер для авто-закрытия через 10 секунд
        self.close_timer = QTimer()
        self.close_timer.setSingleShot(True)
        self.close_timer.timeout.connect(self.accept)
        self.close_timer.start(10000)  # 10 секунд

    def fade_in(self):
        """Анимация появления окна"""
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)

        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(500)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.start()

    def mousePressEvent(self, event):
        """Позволяет перетаскивать окно"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        """Перетаскивание окна"""
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, 'drag_pos'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_pos)
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()

    def closeEvent(self, event):
        """Обработка закрытия окна"""
        if hasattr(self, 'close_timer'):
            self.close_timer.stop()
        event.accept()


class ProjectorWinnerDialog1(QDialog):
    def __init__(self, winner_name, winner_index, total_students, parent=None):
        super().__init__(parent)
        self.winner_name = winner_name
        self.winner_index = winner_index
        self.total_students = total_students
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setStyleSheet("""
            QDialog {
                background-color: rgba(26, 32, 44, 0.95);
                border: 4px solid #9f7aea;
                border-radius: 25px;
            }
        """)

        self.setFixedSize(700, 500)

        self.init_ui()
        self.fade_in()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(25)
        layout.setContentsMargins(40, 40, 40, 40)

        # Заголовок
        title = QLabel("💀 К доске пойдет...")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 48px;
                font-weight: 900;
                color: #9f7aea;
                text-shadow: 3px 3px 6px rgba(0,0,0,0.5);
                padding: 10px;
            }
        """)
        layout.addWidget(title)

        # Имя победителя (ОЧЕНЬ КРУПНОЕ)
        winner_label = QLabel(self.winner_name)
        winner_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        winner_label.setStyleSheet("""
            QLabel {
                font-size: 64px;
                font-weight: 900;
                color: #ffffff;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f56565, stop:0.5 #ed8936, stop:1 #ecc94b);
                padding: 40px 20px;
                border-radius: 20px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                margin: 20px;
            }
        """)
        layout.addWidget(winner_label)

        # Информация
        info_frame = QFrame()
        info_layout = QVBoxLayout()
        info_layout.setSpacing(15)

        sector_label = QLabel(f"Сектор №{self.winner_index + 1} из {self.total_students}")
        sector_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sector_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: 600;
                color: #cbd5e0;
            }
        """)

        congrats_label = QLabel("Поздравляем! Вы идете к доске!")
        congrats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        congrats_label.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-style: italic;
                color: #68d391;
                padding: 10px;
            }
        """)

        info_layout.addWidget(sector_label)
        info_layout.addWidget(congrats_label)
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)

        # Кнопка закрытия
        close_button = QPushButton("✕ ЗАКРЫТЬ (ESC)")
        close_button.setFixedHeight(70)
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #9f7aea;
                color: white;
                border: none;
                border-radius: 15px;
                font-size: 24px;
                font-weight: bold;
                padding: 15px;
                margin-top: 20px;
            }
            QPushButton:hover {
                background-color: #805ad5;
            }
            QPushButton:pressed {
                background-color: #6b46c1;
            }
        """)
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)

        # Горячая клавиша
        QShortcut(QKeySequence("Escape"), self, self.accept)

        self.setLayout(layout)

    def fade_in(self):
        """Анимация появления окна"""
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)

        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(500)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.start()

    def mousePressEvent(self, event):
        """Позволяет перетаскивать окно"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        """Перетаскивание окна"""
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, 'drag_pos'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_pos)
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()