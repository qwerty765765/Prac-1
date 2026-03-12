from business_logic import (
    AuthService, AccessService, CameraService, 
    EventService, AlertService, AdminService
)


class ConsoleMenu:
    def __init__(self):
        self.auth_service = AuthService()
        self.access_service = AccessService(self.auth_service)
        self.camera_service = CameraService(self.auth_service)
        self.event_service = EventService(self.auth_service)
        self.alert_service = AlertService(self.auth_service)
        self.admin_service = AdminService(self.auth_service)
        self.running = True
    
    def clear_screen(self):
        print("\n" * 2)
        print("-" * 60)
    
    def print_header(self, title):
        print("\n" + "-" * 60)
        print(f" {title:^58}")
        print("-" * 60)
    
    def print_user_info(self):
        user = self.auth_service.get_current_user()
        if user:
            print(f"Текущий пользователь: {user.full_name} ({user.role})")
            if user.is_resident():
                print(f"Квартира: {user.apartment}")
            print("-" * 60)
    
    def wait_for_enter(self):
        input("\nНажмите Enter для продолжения...")
    
    def run(self):
        while self.running:
            self.clear_screen()
            self.print_header("СИСТЕМА БЕЗОПАСНОСТИ ЖИЛОГО КОМПЛЕКСА")
            
            if not self.auth_service.get_current_user():
                self._show_auth_menu()
            else:
                self._show_main_menu()
    
    def _show_auth_menu(self):
        self.print_header("АВТОРИЗАЦИЯ")
        
        print("\n1. Войти в систему")
        print("2. Зарегистрироваться")
        print("0. Выход")
        
        choice = input("\nВыберите действие: ")
        
        if choice == '1':
            self._login()
        elif choice == '2':
            self._register()
        elif choice == '0':
            self.running = False
            print("\nДо свидания!")
    
    def _show_main_menu(self):
        user = self.auth_service.get_current_user()
        self.print_user_info()
        
        if user.is_resident():
            self._show_resident_menu()
        elif user.is_guard():
            self._show_guard_menu()
        elif user.is_admin():
            self._show_admin_menu()
    
    def _show_resident_menu(self):
        print("\n1. Просмотр камер")
        print("2. Управление доступом (двери)")
        print("3. Журнал событий")
        print("4. Тревожная кнопка")
        print("0. Выйти из системы")
        
        choice = input("\nВыберите действие: ")
        
        if choice == '1':
            self._view_cameras()
        elif choice == '2':
            self._access_menu()
        elif choice == '3':
            self._view_events()
        elif choice == '4':
            self._panic_button()
        elif choice == '0':
            self.auth_service.logout()
    
    def _show_guard_menu(self):
        print("\n1. Просмотр камер")
        print("2. Управление доступом (двери)")
        print("3. Журнал событий")
        print("4. Активные тревоги")
        print("5. Управление дверями (администрирование)")
        print("0. Выйти из системы")
        
        choice = input("\nВыберите действие: ")
        
        if choice == '1':
            self._view_cameras()
        elif choice == '2':
            self._access_menu()
        elif choice == '3':
            self._view_events()
        elif choice == '4':
            self._manage_alerts()
        elif choice == '5':
            self._manage_doors()
        elif choice == '0':
            self.auth_service.logout()
    
    def _show_admin_menu(self):
        print("\n1. Просмотр камер")
        print("2. Управление доступом (двери)")
        print("3. Журнал событий")
        print("4. Активные тревоги")
        print("5. Управление дверями")
        print("6. Управление пользователями")
        print("0. Выйти из системы")
        
        choice = input("\nВыберите действие: ")
        
        if choice == '1':
            self._view_cameras()
        elif choice == '2':
            self._access_menu()
        elif choice == '3':
            self._view_events()
        elif choice == '4':
            self._manage_alerts()
        elif choice == '5':
            self._manage_doors()
        elif choice == '6':
            self._manage_users()
        elif choice == '0':
            self.auth_service.logout()
    
    def _login(self):
        self.clear_screen()
        self.print_header("ВХОД В СИСТЕМУ")
        
        email = input("Email: ")
        password = input("Пароль: ")
        
        success, message = self.auth_service.login(email, password)
        
        print(f"\n{message}")
        self.wait_for_enter()
    
    def _register(self):
        self.clear_screen()
        self.print_header("РЕГИСТРАЦИЯ НОВОГО ЖИТЕЛЯ")
        
        email = input("Email: ")
        full_name = input("ФИО: ")
        apartment = input("Номер квартиры: ")
        password = input("Пароль: ")
        confirm = input("Подтвердите пароль: ")
        
        if password != confirm:
            print("\nПароли не совпадают!")
            self.wait_for_enter()
            return
        
        success, message = self.auth_service.register(email, password, full_name, apartment)
        
        print(f"\n{message}")
        self.wait_for_enter()
    
    def _view_cameras(self):
        self.clear_screen()
        self.print_header("КАМЕРЫ ВИДЕОНАБЛЮДЕНИЯ")
        self.print_user_info()
        
        cameras = self.camera_service.get_cameras()
        
        if not cameras:
            print("\nНет доступных камер.")
        else:
            for i, camera in enumerate(cameras, 1):
                print(f"\n{i}. {camera}")
            
            choice = input("\nВведите номер камеры для просмотра (0 - назад): ")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(cameras):
                    self._view_single_camera(cameras[idx].id)
        
        self.wait_for_enter()
    
    def _view_single_camera(self, camera_id):
        self.clear_screen()
        self.print_header("ПРОСМОТР КАМЕРЫ")
        
        camera_name, message = self.camera_service.view_camera(camera_id)
        
        if camera_name:
            print(f"\n{message}")
        else:
            print(f"\n{message}")
    
    def _access_menu(self):
        self.clear_screen()
        self.print_header("УПРАВЛЕНИЕ ДОСТУПОМ")
        self.print_user_info()
        
        doors = self.access_service.get_available_doors()
        
        if not doors:
            print("\nНет доступных дверей.")
        else:
            print("\nСписок доступных дверей:")
            for i, door in enumerate(doors, 1):
                print(f"{i}. {door.name}")
            
            choice = input("\nВведите номер двери для открытия (0 - назад): ")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(doors):
                    self._open_door(doors[idx].id)
        
        self.wait_for_enter()
    
    def _open_door(self, door_id):
        success, message = self.access_service.open_door(door_id)
        print(f"\nоткрыто")
    
    def _view_events(self):
        self.clear_screen()
        self.print_header("ЖУРНАЛ СОБЫТИЙ")
        self.print_user_info()
        
        events = self.event_service.get_recent_events(15)
        
        if not events:
            print("\nНет событий для отображения.")
        else:
            for event in events:
                print(f"\n{event}")
        
        self.wait_for_enter()
    
    def _panic_button(self):
        self.clear_screen()
        self.print_header("ТРЕВОЖНАЯ КНОПКА")
        self.print_user_info()
        
        print("\nВНИМАНИЕ!")
        print("Вы собираетесь активировать тревожную кнопку.")
        print("Это вызовет охрану на ваш адрес.")
        
        confirm = input("\nПодтвердите действие (да/нет): ")
        
        if confirm.lower() in ['да', 'yes', 'y']:
            user = self.auth_service.get_current_user()
            message = f"Тревога в квартире {user.apartment}"
            success, result = self.alert_service.create_alert(message)
            print(f"\n{result}")
        else:
            print("\nДействие отменено.")
        
        self.wait_for_enter()
    
    def _manage_alerts(self):
        self.clear_screen()
        self.print_header("АКТИВНЫЕ ТРЕВОГИ")
        self.print_user_info()
        
        alerts = self.alert_service.get_active_alerts()
        
        if not alerts:
            print("\nНет активных тревог.")
        else:
            for i, alert in enumerate(alerts, 1):
                print(f"\n{i}. {alert}")
            
            choice = input("\nВведите номер тревоги для закрытия (0 - назад): ")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(alerts):
                    success, message = self.alert_service.resolve_alert(alerts[idx].id)
                    print(f"\n{message}")
        
        self.wait_for_enter()
    
    def _manage_doors(self):
        self.clear_screen()
        self.print_header("УПРАВЛЕНИЕ ДВЕРЯМИ")
        self.print_user_info()
        
        doors = self.access_service.get_all_doors_admin()
        
        if not doors:
            print("\nНет доступа к этой функции.")
        else:
            for i, door in enumerate(doors, 1):
                print(f"{i}. {door}")
            
            choice = input("\nВведите номер двери для изменения статуса (0 - назад): ")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(doors):
                    door = doors[idx]
                    new_status = not door.is_active
                    success, message = self.access_service.toggle_door_status(
                        door.id, new_status)
                    print(f"\n{message}")
        
        self.wait_for_enter()
    
    def _manage_users(self):
        self.clear_screen()
        self.print_header("УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ")
        self.print_user_info()
        
        users = self.admin_service.get_all_users()
        
        if not users:
            print("\nНет доступа к этой функции.")
        else:
            for i, user in enumerate(users, 1):
                print(f"{i}. ID: {user.id} - {user} - {'активен' if user.is_active else 'заблокирован'}")
            
            choice = input("\nВведите номер пользователя для изменения роли (0 - назад): ")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(users):
                    user = users[idx]
                    print(f"\nТекущая роль: {user.role}")
                    print("Доступные роли: житель, охрана, администратор")
                    new_role = input("Новая роль: ")
                    
                    if new_role in ['житель', 'охрана', 'администратор']:
                        success, message = self.admin_service.change_user_role(
                            user.id, new_role)
                        print(f"\n{message}")
                    else:
                        print("\nНекорректная роль")
        
        self.wait_for_enter()
