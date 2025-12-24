from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import random
import math

class WinnerDialog(QDialog):
    def __init__(self, winner_name, winner_index, total_students, parent=None):
        super().__init__(parent)
        self.winner_name = winner_name
        self.winner_index = winner_index
        self.total_students = total_students
        self.setWindowTitle("💀 К доске пойдет...")
        self.setFixedSize(500, 400)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.FramelessWindowHint)
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
                border: 3px solid #9b59b6;
                border-radius: 15px;
            }
        """)
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Заголовок
        title = QLabel("💀К доске пойдет...💀")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #9b59b6;
                padding: 10px;
            }
        """)
        layout.addWidget(title)
        
        # Карточка победителя
        winner_card = QFrame()
        winner_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #ff6b6b, stop: 0.5 #4ECDC4, stop: 1 #9b59b6);
                border-radius: 12px;
                padding: 20px;
            }
        """)
        winner_card.setFixedHeight(150)
        
        card_layout = QVBoxLayout()
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        winner_label = QLabel(self.winner_name)
        winner_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        winner_label.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-weight: bold;
                color: white;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
        """)
        
        card_layout.addWidget(winner_label)
        winner_card.setLayout(card_layout)
        layout.addWidget(winner_card)
        
        # Информация о победе
        info_frame = QFrame()
        info_layout = QVBoxLayout()
        info_layout.setSpacing(10)
        
        # Сектор
        sector_label = QLabel(f"Сектор №{self.winner_index + 1} из {self.total_students}")
        sector_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sector_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 500;
                color: #2c3e50;
                padding: 5px;
            }
        """)
        
        # Поздравление
        congrats_label = QLabel("Поздравляем! Вы идете к доске!")
        congrats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        congrats_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-style: italic;
                color: #ff504a;
                padding: 5px;
            }
        """)
        
        info_layout.addWidget(sector_label)
        info_layout.addWidget(congrats_label)
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)
        
        # Кнопка закрытия
        close_button = QPushButton("✕ Закрыть")
        close_button.setFixedHeight(45)
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
            QPushButton:pressed {
                background-color: #7d3c98;
            }
        """)
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        # Анимация при появлении
        self.fade_in()
        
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


class WheelDialog(QDialog):
    def __init__(self, api, parent=None):
        super().__init__(parent)
        self.controller = api
        self.parent_window = parent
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
    
    def init_ui(self):
        self.setWindowTitle("🎡 Колесо фортуны")
        self.setFixedSize(700, 700)  # Увеличил размер для лучшего отображения
        
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        self.setLayout(main_layout)
        
        # Заголовок
        title_label = QLabel("🎡 КОЛЕСО ФОРТУНЫ")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 28px; 
            font-weight: bold; 
            color: #9b59b6;
            margin-bottom: 10px;
        """)
        main_layout.addWidget(title_label)
        
        # Информация о классе
        class_info = self.controller.get_class_info()
        info_label = QLabel(
            f"Класс: {class_info['class_name']} | "
            f"Учеников: {class_info['students_count']}"
        )
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("font-size: 14px; color: #666; margin-bottom: 20px;")
        main_layout.addWidget(info_label)
        
        # Колесо
        wheel_container = QWidget()
        wheel_layout = QVBoxLayout()
        wheel_container.setLayout(wheel_layout)
        
        self.wheel_canvas = WheelCanvas(self)
        wheel_layout.addWidget(self.wheel_canvas)
        
        main_layout.addWidget(wheel_container)
        
        # Кнопка вращения
        self.spin_button = QPushButton("🎲 ВРАЩАТЬ КОЛЕСО")
        self.spin_button.setFixedHeight(60)
        self.spin_button.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 18px;
                font-weight: bold;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
                color: #95a5a6;
            }
        """)
        self.spin_button.clicked.connect(self.start_spin)
        
        main_layout.addWidget(self.spin_button)
        
        # Статус
        self.status_label = QLabel("Готово к вращению")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 14px; color: #666; margin-top: 10px;")
        main_layout.addWidget(self.status_label)
    
    def update_status(self, message, color="#666"):
        """Обновляет статусную строку"""
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"font-size: 14px; color: {color}; margin-top: 10px;")
    
    def start_spin(self):
        """Начинает вращение колеса"""
        if self.is_spinning:
            return
        
        students = self.controller.get_all_students()
        if len(students) < 2:
            self.update_status("⚠️ Добавьте хотя бы 2 ученика!", "#e74c3c")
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
        self.update_status("🌀 Колесо вращается...", "#3498db")
        self.speed = 20
        self.current_time = 0
        self.spin_duration = 4000
        
        self.animation_timer.start(16)
    
    def animate_spin(self):
        """Анимация вращения колеса"""
        self.current_time += 16
        
        if self.current_time >= self.spin_duration:
            # Завершаем вращение точно на цели
            self.angle = self.target_angle % 360
            self.wheel_canvas.update()
            
            self.animation_timer.stop()
            self.is_spinning = False
            self.spin_button.setEnabled(True)
            
            # Показываем победителя
            students = self.controller.get_all_students()
            if students and 0 <= self.winner_index < len(students):
                winner = students[self.winner_index]
                self.update_status(f"🎉 Выбран победитель: {winner}", "#27ae60")
                
                # Анимация в главном окне
                if self.parent_window:
                    self.parent_window.result_label.setText(f"🎉 {winner}")
                    self.parent_window.animate_result()
                
                # Показываем красивое окно победителя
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
            self.update_status("⏳ Замедление...", "#f39c12")
        
        # Поворачиваем колесо
        self.angle = (self.angle + self.speed) % 360
        self.wheel_canvas.update()
    
    def show_winner_dialog(self, winner_name, total_students):
        """Показывает красивое окно с победителем"""
        dialog = WinnerDialog(winner_name, self.winner_index, total_students, self)
        dialog.exec()
    
    def closeEvent(self, event):
        """Обработка закрытия окна"""
        if self.is_spinning:
            self.animation_timer.stop()
        event.accept()


class WheelCanvas(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent_wheel = parent
        self.setFixedSize(550, 550)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Центр и радиус колеса
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(center_x, center_y) - 40
        
        # Получаем текущих учеников
        students = self.parent_wheel.controller.get_all_students()
        
        if not students:
            # Рисуем пустое колесо
            painter.setPen(QPen(QColor("#CCCCCC"), 3))
            painter.setBrush(QBrush(QColor("#F0F0F0")))
            painter.drawEllipse(center_x - radius, center_y - radius, 
                              radius * 2, radius * 2)
            
            painter.setPen(QColor("#666666"))
            painter.setFont(QFont("Arial", 16))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, 
                           "Добавьте учеников")
            return
        
        # Цвета для сегментов
        colors = [
            QColor("#FF6B6B"), QColor("#4ECDC4"), QColor("#FFD166"), 
            QColor("#06D6A0"), QColor("#118AB2"), QColor("#EF476F"),
            QColor("#073B4C"), QColor("#7209B7"), QColor("#F15BB5"),
            QColor("#00BBF9"), QColor("#00F5D4"), QColor("#FF9E00")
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
            painter.setPen(QPen(QColor("#FFFFFF"), 2))
            painter.setBrush(QBrush(color))
            
            start_angle = i * segment_angle
            painter.drawPie(center_x - radius, center_y - radius,
                          radius * 2, radius * 2,
                          int(start_angle * 16), int(segment_angle * 16))
            
            # Разделительные линии
            painter.setPen(QPen(QColor("#FFFFFF"), 3))
            angle_rad = math.radians(start_angle)
            x1 = center_x + radius * math.cos(angle_rad)
            y1 = center_y + radius * math.sin(angle_rad)
            painter.drawLine(center_x, center_y, int(x1), int(y1))
        
        # Восстанавливаем состояние для текста
        painter.restore()
        painter.save()
        painter.translate(center_x, center_y)
        painter.rotate(self.parent_wheel.angle)
        
        # Рисуем текст на каждом сегменте
        for i, student in enumerate(students):
            color = colors[i % len(colors)]

            if self.parent_wheel.controller.get_student_color(student) == "#fc5c53":
                painter.setPen(QColor("#fc5c53"))  # Красный для создателя
            else:
                painter.setPen(QColor("#FFFFFF"))  # Белый для остальных
            
            # Укорачиваем длинные имена
            name = student
            if len(name) > 12:
                parts = name.split()
                if len(parts) >= 2:
                    name = f"{parts[0][0]}.{parts[1]}"
                else:
                    name = name[:10] + ".."
            
            painter.save()
            
            # Поворачиваем к центру сегмента
            text_angle = i * segment_angle + segment_angle / 2
            painter.rotate(text_angle)
            
            # Текст ученика
            painter.setPen(QColor("#FFFFFF"))
            painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            text_width = painter.fontMetrics().horizontalAdvance(name)
            
            # Рисуем на правильном расстоянии
            text_radius = radius * 0.6
            text_x = text_radius - text_width / 2
            text_y = 5
            
            # Тень для читаемости
            painter.setPen(QColor("#000000"))
            painter.drawText(int(text_x + 1), int(text_y + 1), name)
            
            painter.setPen(QColor("#FFFFFF"))
            painter.drawText(int(text_x), int(text_y), name)
            
            painter.restore()
        
        painter.restore()
        
        # Стрелка указатель
        arrow_size = 25
        painter.setPen(QPen(QColor("#FF0000"), 4))
        painter.setBrush(QBrush(QColor("#FF0000")))
        
        arrow_points = [
            QPoint(center_x - arrow_size, 20),
            QPoint(center_x + arrow_size, 20),
            QPoint(center_x, 20 + int(arrow_size * 1.5))
        ]
        painter.drawPolygon(QPolygonF([QPointF(p) for p in arrow_points]))
        
        # Центр колеса
        painter.setPen(QPen(QColor("#333333"), 4))
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawEllipse(center_x - 15, center_y - 15, 30, 30)
        
        # Декоративный круг в центре
        painter.setPen(QPen(QColor("#9b59b6"), 2))
        painter.setBrush(QBrush(QColor("#9b59b6")))
        painter.drawEllipse(center_x - 8, center_y - 8, 16, 16)
        
        # Декоративное кольцо
        painter.setPen(QPen(QColor("#34495e"), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)