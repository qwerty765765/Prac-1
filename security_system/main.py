#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from presentation import ConsoleMenu


def main():
    print("-" * 60)
    print("         СИСТЕМА БЕЗОПАСНОСТИ ЖИЛОГО КОМПЛЕКСА")
    print("-" * 60)
    print("\nЗагрузка системы...")
    
    menu = ConsoleMenu()
    
    try:
        menu.run()
    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем.")
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
    finally:
        print("\nСистема завершила работу. До свидания!")


if __name__ == "__main__":
    main()
