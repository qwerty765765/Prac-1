class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_data()
        return cls._instance
    
    def _init_data(self):
        self.users = {
            1: {
                'id': 1,
                'email': 'ivanov@mail.ru',
                'password_hash': '5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8', 
                'role': 'житель',
                'apartment': '42',
                'full_name': 'Иван Иванов',
                'is_active': True
            },
            2: {
                'id': 2,
                'email': 'petrov@mail.ru',
                'password_hash': '5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8',
                'role': 'житель',
                'apartment': '15',
                'full_name': 'Петр Петров',
                'is_active': True
            },
            3: {
                'id': 3,
                'email': 'guard@security.ru',
                'password_hash': '5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8',
                'role': 'охрана',
                'apartment': None,
                'full_name': 'Сергей Охранников',
                'is_active': True
            }
        }
        self.next_user_id = 4
        
        # Двери: id -> {id, name, location, is_active}
        self.doors = {
            1: {'id': 1, 'name': 'Подъезд №1', 'location': 'ул. Ленина, 10', 'is_active': True},
            2: {'id': 2, 'name': 'Подъезд №2', 'location': 'ул. Ленина, 10', 'is_active': True},
            3: {'id': 3, 'name': 'Шлагбаум парковки', 'location': 'ул. Ленина, 10', 'is_active': True},
            4: {'id': 4, 'name': 'Дверь в подвал', 'location': 'ул. Ленина, 10', 'is_active': False}
        }
        
        self.permissions = {
            (1, 1): True,
            (1, 3): True,
            (2, 2): True,
            (3, 1): True,
            (3, 2): True,
            (3, 3): True, 
            (3, 4): True,  
        }
        
        self.cameras = {
            1: {'id': 1, 'name': 'Камера 1 - холл', 'location': 'ул. Ленина, 10, холл'},
            2: {'id': 2, 'name': 'Камера 2 - парковка', 'location': 'ул. Ленина, 10, парковка'},
            3: {'id': 3, 'name': 'Камера 3 - детская площадка', 'location': 'ул. Ленина, 10, двор'},
        }
        
        self.events = [
            {'id': 1, 'type': 'LOGIN', 'user_id': 1, 'door_id': None, 'description': 'Вход в систему', 'timestamp': '2026-03-12 10:15:30', 'success': True},
            {'id': 2, 'type': 'DOOR_OPEN', 'user_id': 1, 'door_id': 1, 'description': 'Открытие двери подъезд №1', 'timestamp': '2026-03-12 10:17:22', 'success': True},
            {'id': 3, 'type': 'ALERT', 'user_id': 2, 'door_id': None, 'description': 'Тревожная кнопка', 'timestamp': '2026-03-12 09:45:10', 'success': True},
        ]
        self.next_event_id = 4
        
        # Тревоги: id -> {id, user_id, message, status, created_at}
        self.alerts = {
            1: {'id': 1, 'user_id': 2, 'message': 'Тревога в квартире 15', 'status': 'closed', 'created_at': '2026-03-12 09:45:10'},
        }
        self.next_alert_id = 2

    def get_user_by_email(self, email):
        for user in self.users.values():
            if user['email'] == email:
                return user.copy()
        return None
    
    def get_user_by_id(self, user_id):
        user = self.users.get(user_id)
        return user.copy() if user else None
    
    def create_user(self, email, password_hash, full_name, apartment):
        user_id = self.next_user_id
        self.users[user_id] = {
            'id': user_id,
            'email': email,
            'password_hash': password_hash,
            'role': 'житель',
            'apartment': apartment,
            'full_name': full_name,
            'is_active': True
        }
        self.next_user_id += 1
        return user_id
    
    def update_user_role(self, user_id, new_role):
        if user_id in self.users:
            self.users[user_id]['role'] = new_role
            return True
        return False
    
    def get_all_users(self):
        return [user.copy() for user in self.users.values()]

    def get_all_doors(self):
        return [door.copy() for door in self.doors.values()]
    
    def get_door_by_id(self, door_id):
        door = self.doors.get(door_id)
        return door.copy() if door else None
    
    def check_permission(self, user_id, door_id):
        user = self.get_user_by_id(user_id)
        if user and user['role'] in ['охрана', 'администратор']:
            return True
        
        return self.permissions.get((user_id, door_id), False)
    
    def update_door_status(self, door_id, is_active):
        if door_id in self.doors:
            self.doors[door_id]['is_active'] = is_active
            return True
        return False
    
    def get_all_cameras(self):
        return [camera.copy() for camera in self.cameras.values()]
    
    def get_cameras_for_user(self, user_id):
        user = self.get_user_by_id(user_id)
        if not user:
            return []
        
        if user['role'] in ['охрана', 'администратор']:
            return self.get_all_cameras()
        
        return [camera.copy() for camera in self.cameras.values()]

    def add_event(self, event_type, user_id, door_id, description, success=True):
        import datetime
        
        event_id = self.next_event_id
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        event = {
            'id': event_id,
            'type': event_type,
            'user_id': user_id,
            'door_id': door_id,
            'description': description,
            'timestamp': timestamp,
            'success': success
        }
        
        self.events.append(event)
        self.next_event_id += 1
        return event_id
    
    def get_events(self, limit=10):
        return [event.copy() for event in self.events[-limit:]]
    
    def get_events_by_user(self, user_id, limit=10):
        user_events = [e for e in self.events if e['user_id'] == user_id]
        return [e.copy() for e in user_events[-limit:]]
        
    def create_alert(self, user_id, message):
        import datetime
        
        alert_id = self.next_alert_id
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        alert = {
            'id': alert_id,
            'user_id': user_id,
            'message': message,
            'status': 'active',
            'created_at': timestamp
        }
        
        self.alerts[alert_id] = alert
        self.next_alert_id += 1
        
        self.add_event('ALERT', user_id, None, f'Тревога: {message}', True)
        
        return alert_id
    
    def get_active_alerts(self):
        return [alert.copy() for alert in self.alerts.values() if alert['status'] == 'active']
    
    def resolve_alert(self, alert_id):
        if alert_id in self.alerts and self.alerts[alert_id]['status'] == 'active':
            self.alerts[alert_id]['status'] = 'closed'
            return True
        return False
