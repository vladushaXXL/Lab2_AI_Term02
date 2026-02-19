#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Задача 2 (Вариант 13)
Декоратор cache для кэширования результатов с подсчетом использований.
Политика: данные хранятся в кэше определенное количество обращений,
после чего кэш сбрасывается.
"""

from functools import wraps
from typing import Dict, Tuple, Any, Callable
import time


class CacheEntry:
    """Класс для хранения записи в кэше."""
    
    def __init__(self, value: str, expiration: int):
        """
        Инициализация записи кэша.
        
        Args:
            value: Значение для кэширования
            expiration: Количество использований до сброса
        """
        self.value = value
        self.expiration = expiration
        self.remaining = expiration
        self.timestamp = time.time()
    
    def use(self) -> Tuple[str, int]:
        """
        Использовать запись кэша.
        
        Returns:
            Tuple[str, int]: Значение и оставшееся количество использований
        """
        self.remaining -= 1
        return self.value, self.remaining
    
    def is_expired(self) -> bool:
        """
        Проверяет, истек ли срок действия кэша.
        
        Returns:
            bool: True если кэш истек
        """
        return self.remaining <= 0
    
    def __str__(self) -> str:
        return f"CacheEntry(value='{self.value}', remaining={self.remaining}/{self.expiration})"


# Хранилище кэша: {db_name: {thing: CacheEntry}}
_cache_storage: Dict[str, Dict[str, CacheEntry]] = {}


def cache(db: str):
    """
    Декоратор для кэширования результатов функции.
    
    Args:
        db: Название базы данных
        
    Returns:
        Callable: Декоратор
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(thing: str, expiration: int = 5) -> str:
            """
            Обертка с кэшированием.
            
            Args:
                thing: Предмет для получения информации
                expiration: Количество использований кэша
                
            Returns:
                str: Информация о предмете
            """
            # Инициализируем хранилище для БД если нужно
            if db not in _cache_storage:
                _cache_storage[db] = {}
            
            db_cache = _cache_storage[db]
            
            # Проверяем наличие в кэше
            if thing in db_cache:
                cache_entry = db_cache[thing]
                
                if not cache_entry.is_expired():
                    # Кэш еще действителен
                    value, remaining = cache_entry.use()
                    return f"Info about: {value} cached in {db}, expire={remaining}"
                else:
                    # Кэш истек - удаляем
                    del db_cache[thing]
            
            # Получаем новые данные
            result = func(thing)
            
            # Создаем новую запись в кэше
            db_cache[thing] = CacheEntry(result, expiration)
            
            return f"Info about: {result} from {db}, now cached with expire={expiration}"
        
        return wrapper
    return decorator


# Декорированная функция для получения информации
@cache(db="postgresql")
def get_info(thing: str) -> str:
    """
    Возвращает информацию о предмете.
    
    Args:
        thing: Название предмета
        
    Returns:
        str: Информация о предмете
    """
    # Симулируем запрос к БД
    info_map = {
        "users": "users table with 1000 records",
        "bike_store": "bicycle store inventory with 50 items",
        "products": "product catalog with 500 items",
        "orders": "orders table with 2500 records",
        "customers": "customers database with 800 entries"
    }
    
    # Если предмет не найден, генерируем информацию
    if thing in info_map:
        return f"{thing} ({info_map[thing]})"
    else:
        return f"{thing} (generic info for '{thing}')"


def demonstrate_cache():
    """Демонстрация работы декоратора кэширования."""
    
    print("\n" + "="*60)
    print("ЗАДАЧА 2: Декоратор кэширования (cache)")
    print("Вариант 13: на любой sql бд postgreSQL")
    print("="*60)
    
    # Тест 1: bike_store с expiration=5
    print("\n📝 ТЕСТ 1: bike_store (expiration=5)")
    print("-" * 40)
    
    thing = "bike_store"
    for i in range(8):  # Вызываем 8 раз, чтобы увидеть сброс кэша
        result = get_info(thing, expiration=5)
        print(f"  {i+1:2d}. {result}")
        if i == 4:  # После 5 использований кэш должен сброситься
            print("  ... кэш истек, следующий запрос обновит данные")
    
    # Тест 2: bike_store с другим expiration
    print("\n📝 ТЕСТ 2: bike_store (expiration=3)")
    print("-" * 40)
    
    for i in range(5):
        result = get_info(thing, expiration=3)
        print(f"  {i+1:2d}. {result}")
    
    # Тест 3: users с expiration=5
    print("\n📝 ТЕСТ 3: users (expiration=5)")
    print("-" * 40)
    
    thing = "users"
    for i in range(8):
        result = get_info(thing, expiration=5)
        print(f"  {i+1:2d}. {result}")
        if i == 4:
            print("  ... кэш истек, следующий запрос обновит данные")
    
    # Тест 4: Разные предметы
    print("\n📝 ТЕСТ 4: Разные предметы")
    print("-" * 40)
    
    test_items = ["products", "orders", "customers", "unknown_item"]
    for item in test_items:
        print(f"\n  {item}:")
        result1 = get_info(item, expiration=3)
        print(f"    {result1}")
        result2 = get_info(item, expiration=3)
        print(f"    {result2}")
        result3 = get_info(item, expiration=3)
        print(f"    {result3}")


def show_cache_status():
    """Показывает состояние кэша."""
    print("\n📊 СОСТОЯНИЕ КЭША:")
    if not _cache_storage:
        print("  Кэш пуст")
        return
    
    for db, entries in _cache_storage.items():
        print(f"\n  База данных: {db}")
        if not entries:
            print("    нет записей")
        else:
            for thing, entry in entries.items():
                print(f"    • {thing}: {entry}")


def interactive_mode():
    """Интерактивный режим для тестирования."""
    print("\n" + "-"*40)
    print("ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print("-"*40)
    
    while True:
        try:
            print("\n" + "="*40)
            print("1. Получить информацию о предмете")
            print("2. Показать состояние кэша")
            print("3. Выход")
            
            choice = input("\nВыберите действие (1-3): ").strip()
            
            if choice == "3":
                break
            elif choice == "2":
                show_cache_status()
            elif choice == "1":
                thing = input("Введите название предмета: ").strip()
                if not thing:
                    print("❌ Название не может быть пустым!")
                    continue
                
                try:
                    exp = input("Введите expiration (по умолчанию 5): ").strip()
                    expiration = int(exp) if exp else 5
                    
                    if expiration <= 0:
                        print("❌ expiration должно быть положительным!")
                        continue
                    
                    # Спрашиваем сколько раз вызвать
                    count = input("Сколько раз вызвать (по умолчанию 1): ").strip()
                    call_count = int(count) if count else 1
                    
                    print(f"\n📝 Результаты ({call_count} вызовов):")
                    for i in range(call_count):
                        result = get_info(thing, expiration=expiration)
                        print(f"  {i+1:2d}. {result}")
                        
                except ValueError:
                    print("❌ Неверный формат числа!")
            else:
                print("❌ Неверный выбор!")
                
        except KeyboardInterrupt:
            print("\nВыход из программы")
            break
        except Exception as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    demonstrate_cache()
    
    # Спрашиваем, хочет ли пользователь интерактивный режим
    choice = input("\nХотите протестировать в интерактивном режиме? (y/n): ").strip().lower()
    if choice in ['y', 'yes', 'да']:
        interactive_mode()
    
    # Показываем финальное состояние кэша
    print("\n" + "="*60)
    show_cache_status()
    print("="*60)