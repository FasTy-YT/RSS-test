from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import datetime


class RankingWindow(QDialog):
    def __init__(self, api, parent=None):
        super().__init__(parent)
        self.api = api
        self.setWindowTitle("🏆 Рейтинг поведения")
        self.setFixedSize(800, 600)

        self.init_ui()
        self.load_ranking()

    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 1. Заголовок
        header = QLabel("🏆 Рейтинг поведения учеников")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
                padding: 5px;
            }
        """)
        layout.addWidget(header)

        # 2. Информация о классе
        class_info = self.api.get_class_info()
        info_label = QLabel(
            f"Класс: {class_info['class_name']} | "
            f"Учеников: {class_info['students_count']} | "
            f"Обновлено: {class_info['last_updated']}"
        )
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #7f8c8d;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(info_label)

        # 3. Таблица рейтинга
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Место", "Ученик", "Баллы", "Уровень", "Изменения", "Действия"])

        # Настройка таблицы
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Стилизация заголовков
        self.table.horizontalHeader().setStyleSheet("""
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                padding: 8px;
                border: none;
                font-size: 13px;
            }
        """)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #f8f9fa;
                gridline-color: #dee2e6;
                font-size: 13px;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
        """)

        layout.addWidget(self.table)

        # 4. Статистика
        self.stats_frame = QFrame()
        self.stats_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                border: 1px solid #dee2e6;
                padding: 12px;
            }
        """)

        self.stats_layout = QHBoxLayout()
        self.stats_layout.setSpacing(20)

        # Места для виджетов статистики
        self.avg_score_label = QLabel()
        self.top_student_label = QLabel()
        self.level_distribution_label = QLabel()

        for label in [self.avg_score_label, self.top_student_label, self.level_distribution_label]:
            label.setStyleSheet("font-size: 13px; color: #2c3e50;")
            self.stats_layout.addWidget(label)

        self.stats_layout.addStretch()
        self.stats_frame.setLayout(self.stats_layout)
        layout.addWidget(self.stats_frame)

        # 5. Кнопки управления
        button_frame = QFrame()
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # Кнопка обновления
        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setFixedHeight(40)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 500;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.clicked.connect(self.load_ranking)

        # Кнопка экспорта
        export_btn = QPushButton("📊 Экспорт")
        export_btn.setFixedHeight(40)
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 500;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #219653;
            }
        """)
        export_btn.clicked.connect(self.export_ranking)

        # Кнопка закрытия
        close_btn = QPushButton("✕ Закрыть")
        close_btn.setFixedHeight(40)
        close_btn.setStyleSheet("""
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
        close_btn.clicked.connect(self.reject)

        button_layout.addWidget(refresh_btn)
        button_layout.addWidget(export_btn)
        button_layout.addStretch()
        button_layout.addWidget(close_btn)

        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        self.setLayout(layout)

    def load_ranking(self):
        """Загружает и отображает рейтинг"""
        result = self.api.get_behavior_ranking()

        if not result["success"]:
            self.table.setRowCount(0)
            self.update_stats({"average_score": 0, "top_student": None, "top_score": 0})
            return

        ranking = result["ranking"]
        self.table.setRowCount(len(ranking))

        for i, student in enumerate(ranking):
            self.add_student_to_table(i, student)

        # Настраиваем ширину колонок
        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(1, 200)  # Фиксированная ширина для имени
        self.table.setColumnWidth(3, 120)  # Фиксированная ширина для уровня

        # Обновляем статистику
        self.update_stats(result)

    def add_student_to_table(self, row_index, student):
        """Добавляет ученика в таблицу"""
        # 1. Место
        place_item = QTableWidgetItem(str(student["rank"]))
        place_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        # Цвета для призовых мест
        if student["rank"] == 1:
            place_item.setBackground(QColor("#FFD700"))  # Золото
            place_item.setForeground(QColor("#000000"))
        elif student["rank"] == 2:
            place_item.setBackground(QColor("#C0C0C0"))  # Серебро
            place_item.setForeground(QColor("#000000"))
        elif student["rank"] == 3:
            place_item.setBackground(QColor("#CD7F32"))  # Бронза
            place_item.setForeground(QColor("#FFFFFF"))

        self.table.setItem(row_index, 0, place_item)

        # 2. Имя ученика (с проверкой на создателя)
        name_item = QTableWidgetItem(student["name"])

        # Проверяем, является ли создателем
        if self.api.get_student_color(student["name"]) == "#fc5c53":
            name_item.setForeground(QColor("#fc5c53"))
            name_item.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            name_item.setIcon(self.get_creator_icon())

        self.table.setItem(row_index, 1, name_item)

        # 3. Баллы
        score_item = QTableWidgetItem(str(student["score"]))
        score_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        # Цвет баллов в зависимости от значения
        score = student["score"]
        if score >= 150:
            score_item.setForeground(QColor("#27ae60"))  # Зеленый
        elif score >= 100:
            score_item.setForeground(QColor("#3498db"))  # Синий
        elif score >= 50:
            score_item.setForeground(QColor("#f39c12"))  # Оранжевый
        else:
            score_item.setForeground(QColor("#e74c3c"))  # Красный

        self.table.setItem(row_index, 2, score_item)

        # 4. Уровень
        level_item = QTableWidgetItem(student["level"])
        level_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setItem(row_index, 3, level_item)

        # 5. Статистика изменений
        stats = self.api.get_student_behavior_stats(student["student_index"])
        if stats["success"]:
            changes_text = f"📈 +{stats['stats']['positive_changes']} | 📉 {stats['stats']['negative_changes']}"
            changes_item = QTableWidgetItem(changes_text)
            changes_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            changes_item.setToolTip(f"Всего изменений: {stats['stats']['total_changes']}")
            self.table.setItem(row_index, 4, changes_item)
        else:
            self.table.setItem(row_index, 4, QTableWidgetItem("Нет данных"))

        # 6. Кнопка истории
        history_btn = QPushButton("📜 История")
        history_btn.setProperty("student_index", student["student_index"])
        history_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 10px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        history_btn.clicked.connect(self.show_student_history)
        self.table.setCellWidget(row_index, 5, history_btn)

    def get_creator_icon(self):
        """Создает иконку для создателя"""
        # Простая иконка через QPixmap
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor("#fc5c53"))
        return QIcon(pixmap)

    def update_stats(self, ranking_result):
        """Обновляет статистику"""
        if not ranking_result["success"]:
            self.avg_score_label.setText("Средний балл: ---")
            self.top_student_label.setText("Лучший ученик: ---")
            self.level_distribution_label.setText("Распределение: ---")
            return

        # Средний балл
        avg_text = f"📊 Средний балл: {ranking_result['average_score']}"
        self.avg_score_label.setText(avg_text)

        # Лучший ученик
        if ranking_result.get('top_student'):
            top_text = f"🥇 Лучший: {ranking_result['top_student']} ({ranking_result['top_score']})"

            # Проверяем, является ли создателем
            if self.api.get_student_color(ranking_result['top_student']) == "#fc5c53":
                top_text = f"👑 Создатель: {ranking_result['top_student']} ({ranking_result['top_score']})"

            self.top_student_label.setText(top_text)
        else:
            self.top_student_label.setText("🥇 Лучший: ---")

        # Распределение по уровням (считаем)
        ranking = ranking_result["ranking"]
        level_counts = {}
        for student in ranking:
            level = student["level"]
            level_counts[level] = level_counts.get(level, 0) + 1

        # Формируем текст распределения
        if level_counts:
            dist_text = "📈 Уровни: "
            dist_items = []
            for level, count in level_counts.items():
                # Берем только эмодзи из уровня
                emoji = ''.join(c for c in level if c.isalpha() or c in "⭐🥇🥈🥉📚⚠️")
                dist_items.append(f"{emoji}×{count}")

            self.level_distribution_label.setText(dist_text + " | ".join(dist_items))
        else:
            self.level_distribution_label.setText("📈 Уровни: ---")

    def show_student_history(self):
        """Показывает историю оценок ученика"""
        btn = self.sender()
        if not btn:
            return

        student_index = btn.property("student_index")
        result = self.api.get_student_behavior_stats(student_index)

        if not result["success"]:
            QMessageBox.warning(self, "Ошибка", "Не удалось загрузить историю")
            return

        stats = result["stats"]

        dialog = QDialog(self)
        dialog.setWindowTitle(f"📊 История оценок: {stats['name']}")
        dialog.setFixedSize(600, 400)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        header = QLabel(f"{stats['name']} - {stats['behavior_level']}")
        header.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #3498db;
                padding: 10px;
                background-color: #f8f9fa;
                border-radius: 8px;
                margin-bottom: 10px;
            }
        """)

        # Проверяем, является ли создателем
        if self.api.get_student_color(stats["name"]) == "#fc5c53":
            header.setText(f"👑 {stats['name']} - {stats['behavior_level']} (Создатель)")
            header.setStyleSheet(header.styleSheet().replace("#3498db", "#fc5c53"))

        layout.addWidget(header)

        # Текущий рейтинг
        score_frame = QFrame()
        score_frame.setStyleSheet("""
            QFrame {
                background-color: #ecf0f1;
                border-radius: 8px;
                padding: 10px;
                margin-bottom: 10px;
            }
        """)

        score_layout = QHBoxLayout()
        score_label = QLabel(f"Текущий рейтинг: <b>{stats['behavior_score']}</b> баллов")
        score_label.setStyleSheet("font-size: 14px;")

        level_label = QLabel(f"Уровень: <b>{stats['behavior_level']}</b>")
        level_label.setStyleSheet("font-size: 14px; color: #e67e22; font-weight: bold;")

        score_layout.addWidget(score_label)
        score_layout.addStretch()
        score_layout.addWidget(level_label)
        score_frame.setLayout(score_layout)
        layout.addWidget(score_frame)

        # Таблица истории
        history_table = QTableWidget()
        history_table.setColumnCount(4)
        history_table.setHorizontalHeaderLabels(["Дата", "Изменение", "Новый балл", "Причина"])
        history_table.horizontalHeader().setStretchLastSection(True)
        history_table.verticalHeader().setVisible(False)

        history = stats.get("history", [])
        history_table.setRowCount(len(history))

        # Сортируем по дате (новые сверху)
        sorted_history = sorted(history, key=lambda x: x.get("timestamp", ""), reverse=True)

        for i, entry in enumerate(sorted_history):
            # Дата
            date_item = QTableWidgetItem(entry.get("timestamp", ""))
            history_table.setItem(i, 0, date_item)

            # Изменение
            change = entry.get("score_change", 0)
            change_text = f"{'+' if change > 0 else ''}{change}"
            change_item = QTableWidgetItem(change_text)
            change_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            if change > 0:
                change_item.setForeground(QColor("#27ae60"))
            elif change < 0:
                change_item.setForeground(QColor("#e74c3c"))

            history_table.setItem(i, 1, change_item)

            # Новый балл
            new_score_item = QTableWidgetItem(str(entry.get("new_score", "")))
            new_score_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            history_table.setItem(i, 2, new_score_item)

            # Причина
            reason_item = QTableWidgetItem(entry.get("reason", ""))
            history_table.setItem(i, 3, reason_item)

        history_table.resizeColumnsToContents()
        layout.addWidget(history_table)

        # Статистика
        stats_text = (
            f"📊 Статистика: Всего изменений: {stats['total_changes']} | "
            f"Положительных: {stats['positive_changes']} | "
            f"Отрицательных: {stats['negative_changes']}"
        )
        stats_label = QLabel(stats_text)
        stats_label.setStyleSheet("font-size: 13px; color: #7f8c8d; padding: 10px 0;")
        layout.addWidget(stats_label)

        dialog.setLayout(layout)
        dialog.exec()

    def export_ranking(self):
        """Экспортирует рейтинг в текстовый файл"""
        result = self.api.get_behavior_ranking()

        if not result["success"]:
            QMessageBox.warning(self, "Ошибка", "Нет данных для экспорта")
            return

        # Предлагаем выбрать файл
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Экспорт рейтинга",
            f"рейтинг_{result['class_name']}_{datetime.now().strftime('%Y%m%d')}.txt",
            "Text Files (*.txt);;All Files (*)"
        )

        if not filename:
            return

        try:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write("=" * 50 + "\n")
                file.write(f"Рейтинг поведения - Класс: {result['class_name']}\n")
                file.write(f"Дата экспорта: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                file.write("=" * 50 + "\n\n")

                file.write(f"Средний балл класса: {result['average_score']}\n")
                file.write(f"Лучший ученик: {result.get('top_student', '---')} ({result.get('top_score', 0)})\n")
                file.write("\n")

                file.write("Рейтинг учеников:\n")
                file.write("-" * 60 + "\n")

                for student in result["ranking"]:
                    # Отмечаем создателя
                    creator_mark = " 👑" if self.api.get_student_color(student["name"]) == "#fc5c53" else ""

                    file.write(
                        f"{student['rank']:2}. {student['name']}{creator_mark:<3} | "
                        f"Баллы: {student['score']:3} | "
                        f"Уровень: {student['level']}\n"
                    )

                file.write("\n" + "=" * 50 + "\n")
                file.write("Создано в Random Student Selector\n")
                file.write("Автор: Головин Максим\n")

            QMessageBox.information(self, "Успех", f"Рейтинг экспортирован в:\n{filename}")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось экспортировать:\n{str(e)}")