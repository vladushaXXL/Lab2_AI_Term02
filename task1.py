#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Задача 1 (Вариант 13)
Декоратор role_required для проверки прав доступа.
Роли: 'admin', 'lead'
"""

from functools import wraps
from typing import Callable, Any


# Глобальная переменная для хранения роли текущего пользователя
user_role = "user"  # По умолчанию обычный пользователь


def role_required(required_role: str) -> Callable:
    """
    Декоратор для проверки наличия необходимой роли у пользователя.
    
    Args:
        required_role: Роль, необходимая для доступа к функции
        
    Returns:
        Callable: Декорированная функция
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            global user_role
            if user_role == required_role:
                print(f"✅ Доступ разрешен для роли '{user_role}'")
                return func(*args, **kwargs)
            else:
                print(f"❌ Доступ запрещен! Требуется роль '{required_role}', у вас '{user_role}'")
                return None
        return wrapper
    return decorator


# Функции для демонстрации (согласно варианту)
@role_required("admin")
def secret_resource() -> str:
    """
    Секретный ресурс, доступный только администраторам.
    """
    return "🔐 Секретные данные: пароли от всех серверов"


@role_required("lead")
def team_management() -> str:
    """
    Управление командой, доступное только лидам.
    """
    return "👥 Панель управления командой: найм, увольнение, KPI"


@role_required("lead")
def project_analytics() -> str:
    """
    Аналитика проекта, доступная лидам.
    """
    return "📊 Аналитика проекта: метрики, графики, отчеты"


def set_user_role(role: str) -> None:
    """
    Устанавливает роль текущего пользователя.
    
    Args:
        role: Новая роль пользователя
    """
    global user_role
    user_role = role
    print(f"\n🔄 Смена пользователя: теперь роль '{user_role}'")


def demonstrate_role_decorator():
    """Демонстрация работы декоратора ролей."""
    
    print("\n" + "="*60)
    print("ЗАДАЧА 1: Декоратор проверки ролей (role_required)")
    print(f"Вариант 13: роли 'admin', 'lead'")
    print("="*60)
    
    # Тест 1: Обычный пользователь
    set_user_role("user")
    print("\n📝 Попытка доступа к secret_resource (требуется admin):")
    result = secret_resource()
    print(f"Результат: {result}")
    
    print("\n📝 Попытка доступа к team_management (требуется lead):")
    result = team_management()
    print(f"Результат: {result}")
    
    # Тест 2: Пользователь с ролью lead
    set_user_role("lead")
    print("\n📝 Попытка доступа к secret_resource (требуется admin):")
    result = secret_resource()
    print(f"Результат: {result}")
    
    print("\n📝 Попытка доступа к team_management (требуется lead):")
    result = team_management()
    print(f"Результат: {result}")
    
    print("\n📝 Попытка доступа к project_analytics (требуется lead):")
    result = project_analytics()
    print(f"Результат: {result}")
    
    # Тест 3: Пользователь с ролью admin
    set_user_role("admin")
    print("\n📝 Попытка доступа к secret_resource (требуется admin):")
    result = secret_resource()
    print(f"Результат: {result}")
    
    print("\n📝 Попытка доступа к team_management (требуется lead):")
    result = team_management()
    print(f"Результат: {result}")


def interactive_mode():
    """Интерактивный режим для проверки."""
    print("\n" + "-"*40)
    print("ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print("-"*40)
    print("Доступные роли: user, lead, admin")
    print("Доступные функции: secret_resource, team_management, project_analytics")
    
    functions = {
        "1": ("secret_resource", secret_resource),
        "2": ("team_management", team_management),
        "3": ("project_analytics", project_analytics)
    }
    
    while True:
        try:
            print("\n" + "="*40)
            print(f"Текущая роль: {user_role}")
            print("1. secret_resource (требуется admin)")
            print("2. team_management (требуется lead)")
            print("3. project_analytics (требуется lead)")
            print("4. Сменить роль")
            print("5. Выход")
            
            choice = input("\nВыберите действие (1-5): ").strip()
            
            if choice == "5":
                break
            elif choice == "4":
                new_role = input("Введите новую роль (user/lead/admin): ").strip().lower()
                if new_role in ["user", "lead", "admin"]:
                    set_user_role(new_role)
                else:
                    print("❌ Неверная роль!")
            elif choice in functions:
                func_name, func = functions[choice]
                print(f"\n📝 Вызов {func_name}:")
                result = func()
                if result:
                    print(f"Результат: {result}")
            else:
                print("❌ Неверный выбор!")
                
        except KeyboardInterrupt:
            print("\nВыход из программы")
            break
        except Exception as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    demonstrate_role_decorator()
    
    # Спрашиваем, хочет ли пользователь интерактивный режим
    choice = input("\nХотите протестировать в интерактивном режиме? (y/n): ").strip().lower()
    if choice in ['y', 'yes', 'да']:
        interactive_mode()