#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Задача 3 (Вариант 13)
Контекстный менеджер safe_write.
При возникновении исключения во время записи откатывает файл в исходное состояние.
"""

import os
import sys
from typing import Optional
import traceback


class SafeWriteException(Exception):
    """Специальное исключение для safe_write."""
    pass


class safe_write:
    """
    Контекстный менеджер для безопасной записи в файл.
    При возникновении исключения откатывает изменения.
    """
    
    def __init__(self, filename: str, encoding: str = 'utf-8'):
        """
        Инициализация контекстного менеджера.
        
        Args:
            filename: Имя файла для записи
            encoding: Кодировка файла
        """
        self.filename = filename
        self.encoding = encoding
        self.backup_content: Optional[str] = None
        self.file = None
        
    def __enter__(self):
        """
        Вход в контекстный менеджер.
        Создает резервную копию файла, если он существует.
        
        Returns:
            file object: Объект файла для записи
        """
        # Сохраняем содержимое файла, если он существует
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding=self.encoding) as f:
                    self.backup_content = f.read()
                print(f"📦 Создана резервная копия файла '{self.filename}'")
            except Exception as e:
                print(f"⚠️ Не удалось создать резервную копию: {e}")
        
        # Открываем файл для записи
        self.file = open(self.filename, 'w', encoding=self.encoding)
        return self.file
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Выход из контекстного менеджера.
        При наличии исключения - откатывает изменения.
        
        Args:
            exc_type: Тип исключения
            exc_val: Значение исключения
            exc_tb: Трассировка исключения
            
        Returns:
            bool: True если исключение обработано
        """
        # Закрываем файл
        if self.file:
            self.file.close()
        
        # Если было исключение
        if exc_type is not None:
            print(f"\n⚠️ Во время записи в файл возникло исключение {exc_type.__name__}")
            print(f"   Детали: {exc_val}")
            
            # Откатываем изменения
            if self.backup_content is not None:
                try:
                    with open(self.filename, 'w', encoding=self.encoding) as f:
                        f.write(self.backup_content)
                    print(f"🔄 Файл восстановлен из резервной копии")
                except Exception as e:
                    print(f"❌ Не удалось восстановить файл: {e}")
            else:
                # Если файла не было, удаляем созданный
                if os.path.exists(self.filename):
                    os.remove(self.filename)
                    print(f"🗑️ Созданный файл удален")
            
            # Исключение обработано
            return True
        
        # Если исключения не было
        print(f"✅ Изменения успешно сохранены в файл '{self.filename}'")
        return False


def create_poems_file():
    """Создает файл со стихами для демонстрации."""
    poems = [
        "Я помню чудное мгновенье:",
        "Передо мной явилась ты,",
        "Как мимолетное виденье,",
        "Как гений чистой красоты.",
        "",
        "В томленьях грусти безнадежной,",
        "В тревогах шумной суеты,",
        "Звучал мне долго голос нежный",
        "И снились милые черты.",
        "",
        "Шли годы. Бурь порыв мятежный",
        "Рассеял прежние мечты,",
        "И я забыл твой голос нежный,",
        "Твои небесные черты.",
        "",
        "— А.С. Пушкин"
    ]
    
    with open('poems.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(poems))
    
    print("📝 Создан файл со стихами 'poems.txt'")


def demonstrate_safe_write():
    """Демонстрация работы контекстного менеджера safe_write."""
    
    print("\n" + "="*60)
    print("ЗАДАЧА 3: Контекстный менеджер safe_write")
    print("Вариант 13: на любом файле с текстом (стихи, песни)")
    print("="*60)
    
    # Создаем файл со стихами
    create_poems_file()
    
    # Тест 1: Успешная запись без исключений
    print("\n📝 ТЕСТ 1: Успешная запись")
    print("-" * 40)
    
    with safe_write('poems.txt') as f:
        f.write("К***\n")
        f.write("Я помню чудное мгновенье...\n")
        f.write("(Отрывок)\n")
    
    # Проверяем содержимое
    print("\n📄 Содержимое файла после записи:")
    with open('poems.txt', 'r', encoding='utf-8') as f:
        print(f.read())
    
    # Тест 2: Запись с исключением
    print("\n📝 ТЕСТ 2: Запись с исключением ValueError")
    print("-" * 40)
    
    try:
        with safe_write('poems.txt') as f:
            f.write("Это строка будет записана\n")
            f.write("И это тоже\n")
            print("🔄 Имитируем ошибку...")
            raise ValueError("Ошибка при записи данных!")
            f.write("Эта строка не должна сохраниться\n")
    except Exception as e:
        print(f"Исключение поймано: {e}")
    
    # Проверяем, что файл восстановлен
    print("\n📄 Содержимое файла после отката:")
    with open('poems.txt', 'r', encoding='utf-8') as f:
        print(f.read())
    
    # Тест 3: Запись в новый файл с исключением
    print("\n📝 ТЕСТ 3: Запись в новый файл с исключением")
    print("-" * 40)
    
    try:
        with safe_write('new_poem.txt') as f:
            f.write("Строка 1\n")
            f.write("Строка 2\n")
            print("🔄 Имитируем ошибку...")
            raise ValueError("Ошибка при создании файла!")
            f.write("Строка 3\n")
    except Exception as e:
        print(f"Исключение поймано: {e}")
    
    # Проверяем, что файл не создан
    if os.path.exists('new_poem.txt'):
        print("\n📄 Содержимое new_poem.txt:")
        with open('new_poem.txt', 'r', encoding='utf-8') as f:
            print(f.read())
    else:
        print("✅ Файл 'new_poem.txt' не был создан (откат сработал)")
    
    # Тест 4: Множественные записи
    print("\n📝 ТЕСТ 4: Множественные успешные записи")
    print("-" * 40)
    
    # Первая успешная запись
    with safe_write('multiple.txt') as f:
        f.write("Первая запись\n")
        f.write("Вторая строка\n")
    
    # Вторая успешная запись
    with safe_write('multiple.txt') as f:
        f.write("Третья запись (перезапись)\n")
        f.write("Четвертая строка\n")
    
    print("\n📄 Содержимое multiple.txt:")
    with open('multiple.txt', 'r', encoding='utf-8') as f:
        print(f.read())


def interactive_mode():
    """Интерактивный режим для тестирования."""
    print("\n" + "-"*40)
    print("ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print("-"*40)
    
    while True:
        try:
            print("\n" + "="*40)
            print("1. Записать в файл")
            print("2. Записать с ошибкой")
            print("3. Показать содержимое файла")
            print("4. Создать файл со стихами")
            print("5. Выход")
            
            choice = input("\nВыберите действие (1-5): ").strip()
            
            if choice == "5":
                break
            elif choice == "4":
                create_poems_file()
            elif choice == "3":
                filename = input("Имя файла для чтения (по умолчанию poems.txt): ").strip()
                filename = filename if filename else "poems.txt"
                
                if os.path.exists(filename):
                    print(f"\n📄 Содержимое {filename}:")
                    with open(filename, 'r', encoding='utf-8') as f:
                        print(f.read())
                else:
                    print(f"❌ Файл {filename} не существует!")
            elif choice in ["1", "2"]:
                filename = input("Имя файла для записи (по умолчанию poems.txt): ").strip()
                filename = filename if filename else "poems.txt"
                
                print("Введите текст для записи (пустая строка для окончания):")
                lines = []
                while True:
                    line = input()
                    if not line:
                        break
                    lines.append(line)
                
                if not lines:
                    print("❌ Нет данных для записи!")
                    continue
                
                try:
                    with safe_write(filename) as f:
                        for line in lines:
                            f.write(line + '\n')
                        
                        if choice == "2":
                            print("🔄 Имитируем ошибку...")
                            raise ValueError("Искусственная ошибка при записи!")
                except Exception as e:
                    print(f"Исключение поймано: {e}")
            else:
                print("❌ Неверный выбор!")
                
        except KeyboardInterrupt:
            print("\nВыход из программы")
            break
        except Exception as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    demonstrate_safe_write()
    
    # Спрашиваем, хочет ли пользователь интерактивный режим
    choice = input("\nХотите протестировать в интерактивном режиме? (y/n): ").strip().lower()
    if choice in ['y', 'yes', 'да']:
        interactive_mode()