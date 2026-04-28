from datetime import datetime
import json
import os
from werkzeug.security import generate_password_hash, check_password_hash

USERS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'users.json')

DEFAULT_USERS = [
    {
        'id': 'TEA001',
        'username': 'admin',
        'password_hash': generate_password_hash('admin123'),
        'role': 'teacher',
        'name': '管理员老师',
        'email': 'admin@school.com',
        'createdAt': datetime.now().isoformat()
    },
    {
        'id': 'STU001',
        'username': 'student1',
        'password_hash': generate_password_hash('student123'),
        'role': 'student',
        'name': '张三',
        'email': 'zhangsan@school.com',
        'class': '高一(1)班',
        'studentId': '2024001',
        'createdAt': datetime.now().isoformat()
    },
    {
        'id': 'STU002',
        'username': 'student2',
        'password_hash': generate_password_hash('student123'),
        'role': 'student',
        'name': '李四',
        'email': 'lisi@school.com',
        'class': '高一(1)班',
        'studentId': '2024002',
        'createdAt': datetime.now().isoformat()
    }
]


def _load_users():
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
            with open(USERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(DEFAULT_USERS, f, ensure_ascii=False, indent=2)
            return DEFAULT_USERS
    except Exception:
        return DEFAULT_USERS


def _save_users(users):
    try:
        os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


class User:
    def __init__(self, user_data):
        self.id = user_data.get('id')
        self.username = user_data.get('username')
        self.password_hash = user_data.get('password_hash')
        self.role = user_data.get('role', 'student')
        self.name = user_data.get('name', '')
        self.email = user_data.get('email', '')
        self.class_ = user_data.get('class', '')
        self.studentId = user_data.get('studentId', '')
        self.createdAt = user_data.get('createdAt', datetime.now().isoformat())

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self, include_sensitive=False):
        data = {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'name': self.name,
            'email': self.email
        }
        if self.role == 'student':
            data['class'] = self.class_
            data['studentId'] = self.studentId
        return data

    def to_full_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'password_hash': self.password_hash,
            'role': self.role,
            'name': self.name,
            'email': self.email,
            'class': self.class_,
            'studentId': self.studentId,
            'createdAt': self.createdAt
        }


def get_user_by_username(username):
    users = _load_users()
    user_data = next((u for u in users if u.get('username') == username), None)
    if user_data:
        return User(user_data)
    return None


def get_user_by_id(user_id):
    users = _load_users()
    user_data = next((u for u in users if u.get('id') == user_id), None)
    if user_data:
        return User(user_data)
    return None


def create_user(username, password, role='student', name='', email='', class_='', student_id=''):
    users = _load_users()
    
    existing = next((u for u in users if u.get('username') == username), None)
    if existing:
        return None, '用户名已存在'
    
    role_prefix = 'TEA' if role == 'teacher' else 'STU'
    count = sum(1 for u in users if u.get('role') == role) + 1
    user_id = f'{role_prefix}{str(count).zfill(3)}'
    
    user_data = {
        'id': user_id,
        'username': username,
        'password_hash': generate_password_hash(password),
        'role': role,
        'name': name or username,
        'email': email,
        'class': class_,
        'studentId': student_id,
        'createdAt': datetime.now().isoformat()
    }
    
    users.append(user_data)
    _save_users(users)
    
    return User(user_data), None


def update_user(user_id, updates):
    users = _load_users()
    index = next((i for i, u in enumerate(users) if u.get('id') == user_id), None)
    
    if index is None:
        return None
    
    if 'password' in updates:
        updates['password_hash'] = generate_password_hash(updates.pop('password'))
    
    users[index].update(updates)
    _save_users(users)
    
    return User(users[index])


def get_all_users(role=None):
    users = _load_users()
    if role:
        users = [u for u in users if u.get('role') == role]
    return [User(u) for u in users]
