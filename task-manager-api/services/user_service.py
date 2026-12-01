import re

from itsdangerous import URLSafeTimedSerializer
from sqlalchemy.orm import selectinload

from database import db
from models.task import Task
from models.user import User
from services.service_error import ServiceError
from utils.dates import utc_now_naive


class UserService:
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')
    VALID_ROLES = {'user', 'admin', 'manager'}

    def list_users(self):
        users = User.query.options(selectinload(User.tasks)).all()
        return [
            {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'active': user.active,
                'created_at': str(user.created_at),
                'task_count': len(user.tasks),
            }
            for user in users
        ]

    def get_user(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError('Usuário não encontrado', 404)
        data = user.to_dict()
        data['tasks'] = [task.to_dict() for task in Task.query.filter_by(user_id=user_id).all()]
        return data

    def create_user(self, data):
        if not isinstance(data, dict) or not data:
            raise ServiceError('Dados inválidos')
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'user')

        if not isinstance(name, str) or not name.strip():
            raise ServiceError('Nome é obrigatório')
        if not email:
            raise ServiceError('Email é obrigatório')
        if not password:
            raise ServiceError('Senha é obrigatória')
        if not isinstance(email, str) or not self.EMAIL_PATTERN.match(email):
            raise ServiceError('Email inválido')
        if not isinstance(password, str) or len(password) < 4:
            raise ServiceError('Senha deve ter no mínimo 4 caracteres')
        if User.query.filter_by(email=email).first():
            raise ServiceError('Email já cadastrado', 409)
        if not isinstance(role, str) or role not in self.VALID_ROLES:
            raise ServiceError('Role inválido')

        user = User(name=name, email=email, role=role)
        user.set_password(password)
        try:
            db.session.add(user)
            db.session.commit()
            return user.to_dict()
        except Exception as error:
            db.session.rollback()
            raise ServiceError('Erro ao criar usuário', 500) from error

    def update_user(self, user_id, data):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError('Usuário não encontrado', 404)
        if not isinstance(data, dict) or not data:
            raise ServiceError('Dados inválidos')

        if 'name' in data:
            if not isinstance(data['name'], str) or not data['name'].strip():
                raise ServiceError('Nome inválido')
            user.name = data['name']
        if 'email' in data:
            email = data['email']
            if not isinstance(email, str) or not self.EMAIL_PATTERN.match(email):
                raise ServiceError('Email inválido')
            existing = User.query.filter_by(email=email).first()
            if existing and existing.id != user_id:
                raise ServiceError('Email já cadastrado', 409)
            user.email = email
        if 'password' in data:
            password = data['password']
            if not isinstance(password, str) or len(password) < 4:
                raise ServiceError('Senha muito curta')
            user.set_password(password)
        if 'role' in data:
            if not isinstance(data['role'], str) or data['role'] not in self.VALID_ROLES:
                raise ServiceError('Role inválido')
            user.role = data['role']
        if 'active' in data:
            if not isinstance(data['active'], bool):
                raise ServiceError('Status ativo inválido')
            user.active = data['active']

        try:
            db.session.commit()
            return user.to_dict()
        except Exception as error:
            db.session.rollback()
            raise ServiceError('Erro ao atualizar', 500) from error

    def delete_user(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError('Usuário não encontrado', 404)
        try:
            for task in Task.query.filter_by(user_id=user_id).all():
                db.session.delete(task)
            db.session.delete(user)
            db.session.commit()
            return {'message': 'Usuário deletado com sucesso'}
        except Exception as error:
            db.session.rollback()
            raise ServiceError('Erro ao deletar', 500) from error

    def list_user_tasks(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError('Usuário não encontrado', 404)
        now = utc_now_naive()
        tasks = Task.query.filter_by(user_id=user_id).all()
        result = []
        for task in tasks:
            overdue = bool(
                task.due_date
                and task.due_date < now
                and task.status not in {'done', 'cancelled'}
            )
            result.append({
                'id': task.id,
                'title': task.title,
                'description': task.description,
                'status': task.status,
                'priority': task.priority,
                'created_at': str(task.created_at),
                'due_date': str(task.due_date) if task.due_date else None,
                'overdue': overdue,
            })
        return result

    def login(self, data, secret_key):
        if not isinstance(data, dict) or not data:
            raise ServiceError('Dados inválidos')
        email = data.get('email')
        password = data.get('password')
        if not isinstance(email, str) or not isinstance(password, str) or not email or not password:
            raise ServiceError('Email e senha são obrigatórios')

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            raise ServiceError('Credenciais inválidas', 401)
        if not user.active:
            raise ServiceError('Usuário inativo', 403)
        db.session.commit()

        return {
            'message': 'Login realizado com sucesso',
            'user': user.to_dict(),
            'token': URLSafeTimedSerializer(secret_key).dumps({'user_id': user.id}),
        }
