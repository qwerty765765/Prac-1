import hashlib
from data_access import Database

class User:
    def __init__(self, user_data):
        self.id = user_data['id']
        self.email = user_data['email']
        self.role = user_data['role']
        self.apartment = user_data.get('apartment')
        self.full_name = user_data.get('full_name', '')
        self.is_active = user_data.get('is_active', True)
    
    def __str__(self):
        return f"{self.full_name} ({self.email}) - {self.role}"
    
    def is_resident(self):
        return self.role == 'житель'
    
    def is_guard(self):
        return self.role == 'охрана'
    
    def is_admin(self):
        return self.role == 'администратор'


class Door:
    def __init__(self, door_data):
        self.id = door_data['id']
        self.name = door_data['name']
        self.location = door_data['location']
        self.is_active = door_data.get('is_active', True)
    
    def __str__(self):
        status = "активна" if self.is_active else "неактивна"
        return f"{self.name} ({self.location}) - {status}"


class Camera:
    def __init__(self, camera_data):
        self.id = camera_data['id']
        self.name = camera_data['name']
        self.location = camera_data['location']
        self.stream_url = camera_data.get('stream_url', '')
    
    def __str__(self):
        return f"{self.name} - {self.location}"


class Event:
    def __init__(self, event_data):
        self.id = event_data['id']
        self.type = event_data['type']
        self.user_id = event_data['user_id']
        self.door_id = event_data.get('door_id')
        self.description = event_data['description']
        self.timestamp = event_data['timestamp']
        self.success = event_data.get('success', True)
    def __str__(self):
        return f"[{self.timestamp}] {self.description}"

class Alert:
    def __init__(self, alert_data):
        self.id = alert_data['id']
        self.user_id = alert_data['user_id']
        self.message = alert_data['message']
        self.status = alert_data['status']
        self.created_at = alert_data['created_at']
    def __str__(self):
        status_str = "АКТИВНА" if self.status == 'active' else "закрыта"
        return f"Тревога #{self.id}: {self.message} [{status_str}]"

class AuthService:
    def __init__(self):
        self.db = Database()
        self.current_user = None
    
    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def login(self, email, password):
        user_data = self.db.get_user_by_email(email)
        if not user_data:
            return False, "Пользователь не найден"
        
        password_hash = self._hash_password(password)
        if user_data['password_hash'] != password_hash:
            return False, "Неверный пароль"
        
        if not user_data.get('is_active', True):
            return False, "Пользователь заблокирован"
        
        self.current_user = User(user_data)
        
        self.db.add_event('LOGIN', user_data['id'], None, 
                         f"Вход в систему: {user_data['email']}", True)
        
        return True, f"Добро пожаловать, {user_data['full_name']}!"
    
    def logout(self):
        if self.current_user:
            user_id = self.current_user.id
            self.current_user = None
            return True, "Выход выполнен успешно"
        return False, "Вы не авторизованы"
    
    def register(self, email, password, full_name, apartment):
        existing = self.db.get_user_by_email(email)
        if existing:
            return False, "Пользователь с таким email уже существует"
        
        password_hash = self._hash_password(password)
        user_id = self.db.create_user(email, password_hash, full_name, apartment)
        
        return True, f"Регистрация успешна! Ваш ID: {user_id}"
    
    def get_current_user(self):
        return self.current_user


class AccessService:
    def __init__(self, auth_service):
        self.db = Database()
        self.auth = auth_service
    
    def get_available_doors(self):
        current_user = self.auth.get_current_user()
        if not current_user:
            return []
        
        all_doors = self.db.get_all_doors()
        available = []
        
        for door_data in all_doors:
            door = Door(door_data)
            if door.is_active and self.db.check_permission(current_user.id, door.id):
                available.append(door)
        
        return available
    
    def open_door(self, door_id):
        current_user = self.auth.get_current_user()
        if not current_user:
            return False, "Необходимо авторизоваться"
        
        door_data = self.db.get_door_by_id(door_id)
        if not door_data:
            return False, "Дверь не найдена"
        
        door = Door(door_data)
        
        if not door.is_active:
            return False, "Дверь неактивна"
        
        if not self.db.check_permission(current_user.id, door_id):
            self.db.add_event('DOOR_OPEN', current_user.id, door_id,
                             f"Неудачная попытка открытия {door.name}", False)
            return False, "Нет прав доступа к этой двери"
        
        self.db.add_event('DOOR_OPEN', current_user.id, door_id,
                         f"Открыта дверь: {door.name}", True)
        
        return True, f"Дверь {door.name} открыта"
    
    def get_all_doors_admin(self):
        current_user = self.auth.get_current_user()
        if not current_user or not (current_user.is_guard() or current_user.is_admin()):
            return []
        
        all_doors = self.db.get_all_doors()
        return [Door(d) for d in all_doors]
    
    def toggle_door_status(self, door_id, is_active):
        current_user = self.auth.get_current_user()
        if not current_user or not (current_user.is_guard() or current_user.is_admin()):
            return False, "Недостаточно прав"
        
        result = self.db.update_door_status(door_id, is_active)
        if result:
            status_str = "активирована" if is_active else "деактивирована"
            self.db.add_event('DOOR_UPDATE', current_user.id, door_id,
                             f"Дверь {door_id} {status_str}", True)
            return True, f"Статус двери изменён"
        return False, "Дверь не найдена"


class CameraService:
    def __init__(self, auth_service):
        self.db = Database()
        self.auth = auth_service
    
    def get_cameras(self):
        current_user = self.auth.get_current_user()
        if not current_user:
            return []
        
        cameras_data = self.db.get_cameras_for_user(current_user.id)
        return [Camera(c) for c in cameras_data]
    
    def view_camera(self, camera_id):
        current_user = self.auth.get_current_user()
        if not current_user:
            return None, "Необходимо авторизоваться"
        
        cameras = self.get_cameras()
        for camera in cameras:
            if camera.id == camera_id:
                self.db.add_event('CAMERA_VIEW', current_user.id, None,
                                 f"Просмотр камеры: {camera.name}", True)
                return camera.name, f"видео {camera.name}"
        
        return None, "Камера не найдена или недоступна"


class EventService:
    def __init__(self, auth_service):
        self.db = Database()
        self.auth = auth_service
    
    def get_recent_events(self, limit=10):
        current_user = self.auth.get_current_user()
        if not current_user:
            return []
        
        if current_user.is_guard() or current_user.is_admin():
            events_data = self.db.get_events(limit)
        else:
            events_data = self.db.get_events_by_user(current_user.id, limit)
        
        return [Event(e) for e in events_data]


class AlertService:
    def __init__(self, auth_service):
        self.db = Database()
        self.auth = auth_service
    
    def create_alert(self, message):
        current_user = self.auth.get_current_user()
        if not current_user:
            return False, "Необходимо авторизоваться"
        
        alert_id = self.db.create_alert(current_user.id, message)
        return True, f"Тревога #{alert_id} зарегистрирована"
    
    def get_active_alerts(self):
        current_user = self.auth.get_current_user()
        if not current_user or not (current_user.is_guard() or current_user.is_admin()):
            return []
        
        alerts_data = self.db.get_active_alerts()
        return [Alert(a) for a in alerts_data]
    
    def resolve_alert(self, alert_id):
        current_user = self.auth.get_current_user()
        if not current_user or not (current_user.is_guard() or current_user.is_admin()):
            return False, "Недостаточно прав"
        
        result = self.db.resolve_alert(alert_id)
        if result:
            self.db.add_event('ALERT_RESOLVE', current_user.id, None,
                             f"Тревога #{alert_id} закрыта", True)
            return True, f"Тревога #{alert_id} закрыта"
        return False, "Тревога не найдена или уже закрыта"


class AdminService:
    def __init__(self, auth_service):
        self.db = Database()
        self.auth = auth_service
    
    def get_all_users(self):
        current_user = self.auth.get_current_user()
        if not current_user or not current_user.is_admin():
            return []
        
        users_data = self.db.get_all_users()
        return [User(u) for u in users_data]
    
    def change_user_role(self, user_id, new_role):
        current_user = self.auth.get_current_user()
        if not current_user or not current_user.is_admin():
            return False, "Недостаточно прав"
        
        if new_role not in ['житель', 'охрана', 'администратор']:
            return False, "Некорректная роль"
        
        result = self.db.update_user_role(user_id, new_role)
        if result:
            self.db.add_event('ROLE_CHANGE', current_user.id, None,
                             f"Изменена роль пользователя {user_id} на {new_role}", True)
            return True, f"Роль пользователя изменена на {new_role}"
        return False, "Пользователь не найден"
