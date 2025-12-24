import json
import os
import random
from datetime import datetime
from typing import List, Dict, Any, Optional

class StudentModel:
    def __init__(self, filepath: str = None):
        """
        Инициализация модели с поддержкой нескольких классов.

        Args:
            filepath: Путь к JSON файлу (если None, используется фиксированный путь)
        """
        import os

        # ФИКСИРОВАННЫЙ ПУТЬ: всегда models/students/classes.json
        if filepath is None:
            # Определяем базовую директорию - где находится models/model.py
            models_dir = os.path.dirname(os.path.abspath(__file__))

            # Строим путь: models/students/classes.json
            self.filepath = os.path.join(models_dir, "students", "classes.json")
        else:
            # Если путь передан - используем его (но конвертируем в абсолютный)
            self.filepath = os.path.abspath(filepath)

        # Гарантируем что папка students существует
        students_dir = os.path.dirname(self.filepath)
        if not os.path.exists(students_dir):
            os.makedirs(students_dir, exist_ok=True)
            print(f"📁 Создана папка: {students_dir}")

        print(f"🎯 ФИКСИРОВАННЫЙ ПУТЬ К ДАННЫМ: {self.filepath}")
        print(f"   Папка существует: {os.path.exists(os.path.dirname(self.filepath))}")
        print(f"   Файл существует: {os.path.exists(self.filepath)}")

        # ИНИЦИАЛИЗИРУЕМ ПУСТУЮ СТРУКТУРУ
        self.data = {
            "current": "",
            "classes": {},
            "last_updated": ""
        }
        self.load_from_json()
    
    def load_from_json(self) -> None:
        """Загружает данные из JSON файла"""
        try:
            if not os.path.exists(self.filepath):
                print(f"📁 Файл {self.filepath} не найден. Создаю новый...")
                self.save_to_json()
                return
            
            with open(self.filepath, 'r', encoding='utf-8') as file:
                loaded_data = json.load(file)

                # ВАЖНО: ЗАМЕНЯЕМ данные, а не обновляем!
                self.data = loaded_data

                # Гарантируем что есть обязательные поля
                if "current" not in self.data:
                    self.data["current"] = ""
                if "classes" not in self.data:
                    self.data["classes"] = {}
                if "last_updated" not in self.data:
                    self.data["last_updated"] = ""
                
                print(f"✅ Данные загружены. Текущий класс: {self.data['current']}")
                
        except json.JSONDecodeError as e:
            print(f"❌ Ошибка в формате JSON: {e}")
            print("Создаю новый файл с начальными данными...")
            self.save_to_json()
        except Exception as e:
            print(f"❌ Ошибка при загрузке файла: {e}")
    
    def save_to_json(self) -> bool:
        """Сохраняет данные в JSON файл"""
        try:
            self.data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Создаем папку если нужно
            directory = os.path.dirname(self.filepath)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
            
            # Сохраняем
            with open(self.filepath, 'w', encoding='utf-8') as file:
                json.dump(self.data, file, indent=2, ensure_ascii=False)
            
            print(f"💾 Данные сохранены в {self.filepath}")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при сохранении: {e}")
            return False
    
    # --- Методы для работы с классами ---
    
    def get_current_class(self) -> str:
        """Возвращает текущий класс"""
        return self.data.get("current", "")
    
    def get_current_students(self) -> List[Dict]:
        """Возвращает список учеников текущего класса"""
        class_name = self.get_current_class()
        return self.data["classes"].get(class_name, [])
    
    def get_current_students_list(self) -> List[str]:
        """Возвращает список имен учеников текущего класса"""
        students = self.get_current_students()
        return [s.get("name", "Без имени") for s in students]
    
    def change_class(self, class_name: str) -> bool:
        """
        Меняет текущий класс.
        
        Args:
            class_name: Название класса
            
        Returns:
            bool: True если успешно, False если класс не найден
        """
        if class_name in self.data["classes"]:
            self.data["current"] = class_name
            print(f"🔄 Класс изменен на: {class_name}")
            return True
        print(f"❌ Класс {class_name} не найден")
        return False
    
    def add_class(self, class_name: str) -> bool:
        """
        Добавляет новый класс.
        
        Args:
            class_name: Название нового класса
            
        Returns:
            bool: True если успешно, False если класс уже существует
        """
        if class_name not in self.data["classes"]:
            self.data["classes"][class_name] = []
            print(f"➕ Добавлен новый класс: {class_name}")
            self.save_to_json()
            return True
        print(f"⚠️ Класс {class_name} уже существует")
        return False
    
    def remove_class(self, class_name: str) -> bool:
        """
        Удаляет класс.
        
        Args:
            class_name: Название класса для удаления
            
        Returns:
            bool: True если успешно, False если ошибка
        """
        if class_name in self.data["classes"]:
            # Нельзя удалить текущий класс если он последний
            if class_name == self.get_current_class() and len(self.data["classes"]) <= 1:
                print("❌ Нельзя удалить последний класс")
                return False
            
            # Удаляем класс
            del self.data["classes"][class_name]
            print(f"🗑️ Класс удален: {class_name}")
            
            # Если удалили текущий класс, выбираем другой
            if class_name == self.get_current_class():
                available = list(self.data["classes"].keys())
                if available:
                    self.data["current"] = available[0]
                    print(f"🔄 Текущий класс изменен на: {available[0]}")
            
            self.save_to_json()
            return True
        print(f"❌ Класс {class_name} не найден")
        return False
    
    def get_all_classes(self) -> List[str]:
        """Возвращает список всех классов"""
        return list(self.data["classes"].keys())
    
    # --- Методы для работы с учениками (работают в текущем классе) ---
    
    def get_random_student(self) -> Optional[Dict]:
        """Выбирает случайного ученика из текущего класса"""
        students = self.get_current_students()
        
        if not students:
            return None
        
        # Просто выбираем случайного (без фильтрации active)
        selected = random.choice(students)
        
        # Если хотим сохранять статистику, можно добавить поле times_selected тут
        # Но по твоей структуре его нет, так что просто возвращаем
        
        return selected

    def add_student(self, name: str) -> bool:
        """
        Добавляет ученика в текущий класс.
        """
        if not name or not name.strip():
            print("❌ Имя ученика не может быть пустым")
            return False
        
        name = name.strip()
        students = self.get_current_students()
        
        # Проверяем, нет ли уже такого ученика
        existing_names = [s.get("name", "").lower() for s in students]
        if name.lower() in existing_names:
            print(f"❌ Ученик '{name}' уже существует")
            return False
        
        # Создаем нового ученика (простая структура)
        new_student = {
            "id": len(students) + 1,
            "name": name
        }
        
        # Добавляем в текущий класс
        class_name = self.get_current_class()
        self.data["classes"][class_name].append(new_student)
        
        print(f"✅ Ученик '{name}' добавлен в класс {class_name}")
        return self.save_to_json()
    
    def remove_student(self, index: int) -> bool:
        """
        Удаляет ученика по индексу из текущего класса.
        
        Args:
            index: Индекс ученика
            
        Returns:
            bool: True если успешно, False если ошибка
        """
        class_name = self.get_current_class()
        students = self.data["classes"].get(class_name, [])
        
        if index < 0 or index >= len(students):
            print(f"❌ Неверный индекс: {index}. Доступно: 0-{len(students)-1}")
            return False
        
        # Получаем имя для сообщения
        student_name = students[index].get("name", "Без имени")
        
        # Удаляем ученика
        removed = students.pop(index)
        
        # Обновляем ID оставшихся учеников
        for i, student in enumerate(students, 1):
            student["id"] = i
        
        print(f"🗑️ Удален ученик: {student_name}")
        return self.save_to_json()
    
    def update_student(self, index: int, **kwargs) -> bool:
        """
        Обновляет данные ученика.
        
        Args:
            index: Индекс ученика
            **kwargs: Поля для обновления (name, active и т.д.)
            
        Returns:
            bool: True если успешно
        """
        class_name = self.get_current_class()
        students = self.data["classes"].get(class_name, [])
        
        if index < 0 or index >= len(students):
            return False
        
        # Обновляем поля
        for key, value in kwargs.items():
            students[index][key] = value
        
        return self.save_to_json()
    
    # --- Вспомогательные методы ---
    
    def get_student_count(self) -> int:
        """Возвращает количество учеников в текущем классе"""
        return len(self.get_current_students())
    
    def get_total_students_count(self) -> int:
        """Возвращает общее количество учеников во всех классах"""
        total = 0
        for class_students in self.data["classes"].values():
            total += len(class_students)
        return total
    
    def export_class(self, class_name: str) -> Optional[Dict]:
        """Экспортирует данные класса"""
        if class_name in self.data["classes"]:
            return {
                "class_name": class_name,
                "students": self.data["classes"][class_name],
                "exported_at": datetime.now().isoformat()
            }
        return None
    
    def import_class(self, class_data: Dict) -> bool:
        """Импортирует данные класса"""
        class_name = class_data.get("class_name")
        students = class_data.get("students", [])
        
        if not class_name or class_name in self.data["classes"]:
            return False
        
        self.data["classes"][class_name] = students
        return self.save_to_json()
    
    def rename_class(self, old_name: str, new_name: str) -> bool:
        if old_name not in self.data["classes"]:
            print(f"❌ {old_name} Класс не найден!")
            return False

        if new_name in self.data["classes"]:
            print(f"❌ {new_name} Класс уже существует!")
            return False
        
        if not new_name or not new_name.strip():
            print(f"❌ {new_name} Класс не может быть пустым!")
            return False
        
        new_name = new_name.strip()

        self.data["classes"][new_name] = self.data["classes"].pop(old_name)

        if self.data["current"] == old_name:
            self.data["current"] = new_name

        print(f"✅ Успешно класс {old_name} переминован в {new_name}")
        return self.save_to_json()

    #----Методы для рейтинга поведения----

    def add_behavior_score(self, student_index: int, score_change: int, reason: str = "") -> bool:
        """
        Добавляет/вычитает баллы за поведение ученику.
        """
        class_name = self.get_current_class()

        if class_name not in self.data["classes"]:
            print(f"❌ Класс {class_name} не найден")
            return False

        students = self.data["classes"][class_name]

        if student_index < 0 or student_index >= len(students):
            print(f"❌ Неверный индекс ученика: {student_index}")
            return False

        # Инициализируем поля если их нет
        if "behavior_score" not in students[student_index]:
            students[student_index]["behavior_score"] = 100

        if "behavior_history" not in students[student_index]:
            students[student_index]["behavior_history"] = []

        # Обновляем баллы
        current_score = students[student_index]["behavior_score"]
        new_score = max(0, min(200, current_score + score_change))
        students[student_index]["behavior_score"] = new_score

        # Добавляем в историю
        history_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "score_change": score_change,
            "new_score": new_score,
            "reason": reason
        }
        students[student_index]["behavior_history"].append(history_entry)

        # Обновляем уровень
        self._update_student_level(class_name, student_index)

        print(f"✅ Баллы обновлены: {students[student_index]['name']} "
              f"{'+' if score_change > 0 else ''}{score_change} = {new_score}")

        return self.save_to_json()

    def _update_student_level(self, class_name: str, student_index: int) -> None:
        """Обновляет уровень ученика на основе баллов"""
        students = self.data["classes"].get(class_name, [])

        if student_index >= len(students):
            return

        student = students[student_index]
        score = student.get("behavior_score", 100)

        # Определяем уровень
        if score >= 180:
            level = "⭐ Суперзвезда"
        elif score >= 150:
            level = "🥇 Лидер"
        elif score >= 120:
            level = "🥈 Активный"
        elif score >= 80:
            level = "🥉 Старательный"
        elif score >= 50:
            level = "📚 Новичок"
        else:
            level = "⚠️ Требует внимания"

        student["behavior_level"] = level

    def get_behavior_stats(self, student_index: int) -> dict:
        """Возвращает статистику поведения ученика"""
        class_name = self.get_current_class()
        students = self.data["classes"].get(class_name, [])

        if student_index >= len(students):
            return {}

        student = students[student_index]

        # Инициализируем если нет
        if "behavior_score" not in student:
            student["behavior_score"] = 100
        if "behavior_history" not in student:
            student["behavior_history"] = []
        if "behavior_level" not in student:
            self._update_student_level(class_name, student_index)

        return {
            "name": student.get("name", ""),
            "behavior_score": student.get("behavior_score", 100),
            "behavior_level": student.get("behavior_level", "🥉 Старательный"),
            "history": student.get("behavior_history", []),
            "total_changes": len(student.get("behavior_history", [])),
            "positive_changes": len([h for h in student.get("behavior_history", [])
                                     if h.get("score_change", 0) > 0]),
            "negative_changes": len([h for h in student.get("behavior_history", [])
                                     if h.get("score_change", 0) < 0])
        }

    def get_class_behavior_ranking(self) -> list:
        """
        Возвращает рейтинг класса по поведению.

        Returns:
            list: Список учеников отсортированный по баллам (по убыванию)
        """
        class_name = self.get_current_class()
        students = self.data["classes"].get(class_name, [])

        if not students:
            return []

        # Инициализируем баллы если их нет
        for student in students:
            if "behavior_score" not in student:
                student["behavior_score"] = 100
            if "behavior_level" not in student:
                self._update_student_level(class_name, students.index(student))

        # Сортируем по баллам (по убыванию)
        sorted_students = sorted(students,
                                 key=lambda x: x.get("behavior_score", 100),
                                 reverse=True)

        result = []
        for i, student in enumerate(sorted_students):
            result.append({
                "name": student.get("name", ""),
                "score": student.get("behavior_score", 100),
                "level": student.get("behavior_level", "🥉 Старательный"),
                "student_index": students.index(student),  # Оригинальный индекс в классе
                "rank": i + 1
            })

        return result


    def is_creator(self, student_name: str)-> bool:
        """
            Проверяет, является ли ученик создателем приложения.

            Args:
                student_name: Имя ученика для проверки

            Returns:
                bool: True если это создатель
            """
        creator_names = ["Головин Максим", "Максим Головин"]
        return any(creator.lower() in student_name.lower() for creator in creator_names)


test = StudentModel()
test.__init__()