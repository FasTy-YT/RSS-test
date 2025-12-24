import sys
import os
import datetime

# Добавляем пути к модулям
sys.path.append(os.path.join(os.path.dirname(__file__), 'models'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'ui'))

from models.model import StudentModel

class Controller:
    """
    API для работы с учениками и классами.
    Обрабатывает команды от UI и управляет моделью.
    """
    
    def __init__(self, model: StudentModel = None):
        """
        Инициализация API.
        
        Args:
            model: Модель данных (если None, создается новая)
        """
        self.model = model or StudentModel()
    
    # --- Управление классами ---
    
    def get_all_classes(self) -> list:
        """
        Возвращает список всех доступных классов.
        
        Returns:
            list: Список названий классов
        """
        return self.model.get_all_classes()
    
    def get_current_class(self) -> str:
        """
        Возвращает текущий выбранный класс.
        
        Returns:
            str: Название текущего класса
        """
        return self.model.get_current_class()
    
    def change_class(self, class_name: str) -> dict:
        """
        Меняет текущий класс.
        
        Args:
            class_name: Название класса для выбора
            
        Returns:
            dict: Результат операции
        """
        success = self.model.change_class(class_name)
        
        return {
            "success": success,
            "message": f"Класс изменен на {class_name}" if success 
                      else f"Класс {class_name} не найден",
            "current_class": self.get_current_class(),
            "students_count": self.model.get_student_count()
        }
    
    def add_class(self, class_name: str) -> dict:
        """
        Добавляет новый класс.
        
        Args:
            class_name: Название нового класса
            
        Returns:
            dict: Результат операции
        """
        if not class_name or not class_name.strip():
            return {
                "success": False,
                "error": "Название класса не может быть пустым"
            }
        
        class_name = class_name.strip()
        success = self.model.add_class(class_name)
        
        if success:
            return {
                "success": True,
                "message": f"Класс '{class_name}' создан",
                "class_name": class_name,
                "all_classes": self.get_all_classes()
            }
        else:
            return {
                "success": False,
                "error": f"Класс '{class_name}' уже существует"
            }
    
    def remove_class(self, class_name: str) -> dict:
        """
        Удаляет класс (с подтверждением в UI).
        
        Args:
            class_name: Название класса для удаления
            
        Returns:
            dict: Результат операции
        """
        if class_name not in self.get_all_classes():
            return {
                "success": False,
                "error": f"Класс '{class_name}' не найден"
            }
        
        # Проверяем, не пытаемся ли удалить последний класс
        all_classes = self.get_all_classes()
        if len(all_classes) <= 1:
            return {
                "success": False,
                "error": "Нельзя удалить последний класс"
            }
        
        # Удаляем класс из модели
        success = self.model.remove_class(class_name)
        
        if success:
            # Если удалили текущий класс, переключаемся на первый доступный
            if class_name == self.get_current_class():
                new_class = self.get_all_classes()[0]
                self.change_class(new_class)
            
            return {
                "success": True,
                "message": f"Класс '{class_name}' удален",
                "current_class": self.get_current_class(),
                "all_classes": self.get_all_classes()
            }
        else:
            return {
                "success": False,
                "error": f"Не удалось удалить класс '{class_name}'"
            }
    
    # --- Работа с учениками (работают в текущем классе) ---
    
    def get_all_students(self) -> list:
        """
        Возвращает список всех учеников текущего класса.
        
        Returns:
            list: Список имен учеников
        """
        return self.model.get_current_students_list()
    
    def get_random_student(self) -> dict:
        """
        Выбирает случайного ученика из текущего класса.
        
        Returns:
            dict: Информация о выбранном ученике или ошибка
        """
        student = self.model.get_random_student()
        
        if not student:
            return {
                "success": False,
                "error": "Список учеников пуст"
            }
        
        return {
            "success": True,
            "student": student,
            "class_name": self.get_current_class()
        }
    
    def add_student(self, name: str) -> dict:
        """
        Добавляет ученика в текущий класс.
        
        Args:
            name: Имя ученика
            
        Returns:
            dict: Результат операции
        """
        if not name or not name.strip():
            return {
                "success": False,
                "error": "Имя ученика не может быть пустым"
            }
        
        name = name.strip()
        success = self.model.add_student(name)
        
        return {
            "success": success,
            "message": f"Ученик '{name}' добавлен в {self.get_current_class()}" 
                      if success else f"Ученик '{name}' уже существует",
            "students_count": self.model.get_student_count()
        }
    
    def remove_student(self, index: int) -> dict:
        """
        Удаляет ученика по индексу из текущего класса.
        
        Args:
            index: Индекс ученика
            
        Returns:
            dict: Результат операции
        """
        success = self.model.remove_student(index)
        
        return {
            "success": success,
            "message": f"Ученик удален" if success 
                      else f"Не удалось удалить ученика с индексом {index}",
            "students_count": self.model.get_student_count()
        }
    
    def get_class_info(self) -> dict:
        """
        Возвращает информацию о текущем классе.
        
        Returns:
            dict: Информация о классе
        """
        return {
            "class_name": self.get_current_class(),
            "students_count": self.model.get_student_count(),
            "all_classes_count": len(self.get_all_classes()),
            "last_updated": self.model.data.get("last_updated", "")
        }
    
    def refresh_data(self) -> dict:
        """
        Обновляет данные из файла.
        
        Returns:
            dict: Результат операции
        """
        self.model.load_from_json()
        
        return {
            "success": True,
            "message": "Данные обновлены",
            "data": self.get_class_info()
        }
    
    def save_data(self) -> dict:
        """
        Сохраняет данные в файл.
        
        Returns:
            dict: Результат операции
        """
        success = self.model.save_to_json()
        
        return {
            "success": success,
            "message": "Данные сохранены" if success else "Ошибка сохранения"
        }
    
    def rename_class(self, old_name: str, new_name: str) -> dict:
        if not old_name or not new_name:
            return {
                "success": False,
                "error": "Названия классов не могут быть пустыми!"
            }
        
        success = self.model.rename_class(old_name.strip(), new_name.strip())

        if success:
            return {
                "success": True,
                "message": f"Класс '{old_name}' успешно переминован в '{new_name}'",
                "old_name": old_name,
                "new_name": new_name,
                "current_class": self.model.get_current_class(),
                "all_classes": self.model.get_all_classes()
            }
        else:
            return{
                "success": False,
                "error": "Не удалось переминовать класс!"
            }

    #=====Для рейтинга поведения=====

    def rate_behavior(self, student_index: int, score_change: int, reason: str = "") -> dict:
        """
        Оценивает поведение ученика.

        Args:
            student_index: Индекс ученика в текущем классе (0-based)
            score_change: Изменение баллов (-5, -2, 0, +3, +5)
            reason: Причина оценки (опционально)

        Returns:
            dict: Результат операции
        """
        students = self.get_all_students()

        if student_index < 0 or student_index >= len(students):
            return {
                "success": False,
                "error": f"Неверный индекс ученика: {student_index}. Доступно: 0-{len(students) - 1}"
            }

        # Проверяем допустимые значения оценки
        allowed_scores = [-5, -2, 0, 3, 5]
        if score_change not in allowed_scores:
            return {
                "success": False,
                "error": f"Недопустимое изменение баллов: {score_change}. Допустимо: {allowed_scores}"
            }

        # Применяем оценку через модель
        success = self.model.add_behavior_score(student_index, score_change, reason)

        if success:
            student_name = students[student_index]
            # Получаем обновленные данные
            stats = self.model.get_behavior_stats(student_index)

            return {
                "success": True,
                "message": f"Оценка поведения для '{student_name}': {'+' if score_change > 0 else ''}{score_change} баллов",
                "student_name": student_name,
                "score_change": score_change,
                "new_score": stats["behavior_score"],
                "new_level": stats["behavior_level"]
            }
        else:
            return {
                "success": False,
                "error": "Не удалось обновить рейтинг. Проверьте логи."
            }

    def get_student_behavior_stats(self, student_index: int) -> dict:
        """
        Возвращает статистику поведения конкретного ученика.

        Args:
            student_index: Индекс ученика в текущем классе

        Returns:
            dict: Статистика поведения
        """
        students = self.get_all_students()

        if student_index < 0 or student_index >= len(students):
            return {
                "success": False,
                "error": f"Неверный индекс ученика: {student_index}"
            }

        stats = self.model.get_behavior_stats(student_index)

        if not stats:
            return {
                "success": False,
                "error": "Не удалось получить статистику ученика"
            }

        return {
            "success": True,
            "student_name": students[student_index],
            "stats": stats
        }

    def get_behavior_ranking(self) -> dict:
        """
        Возвращает рейтинг класса по поведению.

        Returns:
            dict: Рейтинг и статистика класса
        """
        # Получаем рейтинг из модели
        ranking = self.model.get_class_behavior_ranking()

        if not ranking:
            return {
                "success": False,
                "error": "В классе нет учеников или не удалось получить рейтинг",
                "ranking": [],
                "class_name": self.get_current_class(),
                "total_students": 0,
                "average_score": 0
            }

        # Считаем средний балл
        total_score = sum(student["score"] for student in ranking)
        average_score = total_score / len(ranking)

        return {
            "success": True,
            "ranking": ranking,
            "class_name": self.get_current_class(),
            "total_students": len(ranking),
            "average_score": round(average_score, 1),
            "top_student": ranking[0]["name"] if ranking else None,
            "top_score": ranking[0]["score"] if ranking else 0
        }

    def get_detailed_ranking(self) -> dict:
        """
        Возвращает подробный рейтинг с историей.

        Returns:
            dict: Подробная статистика
        """
        ranking_result = self.get_behavior_ranking()

        if not ranking_result["success"]:
            return ranking_result

        # Добавляем дополнительную статистику
        ranking = ranking_result["ranking"]

        # Считаем распределение по уровням
        level_distribution = {}
        for student in ranking:
            level = student["level"]
            level_distribution[level] = level_distribution.get(level, 0) + 1

        # Находим самого активного (по количеству изменений)
        most_active = None
        max_changes = 0

        for student in ranking:
            stats = self.model.get_behavior_stats(student["student_index"])
            total_changes = stats["total_changes"]

            if total_changes > max_changes:
                max_changes = total_changes
                most_active = student["name"]

        return {
            **ranking_result,  # Включаем все из базового рейтинга
            "level_distribution": level_distribution,
            "most_active_student": most_active,
            "max_changes": max_changes,
            "ranking_generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    def get_student_color(self, student_name: str) -> str:
        """
        Возвращает цвет для отображения имени ученика.

        Args:
            student_name: Имя ученика

        Returns:
            str: HEX цвет (#ffffff)
        """
        if self.model.is_creator(student_name):
            return "#fc5c53"  # Красный для создателя
        return "#000000"  # Черный для остальных