from datetime import timedelta

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from services.service_error import ServiceError
from utils.dates import utc_now_naive


class ReportService:
    def summary(self):
        now = utc_now_naive()
        seven_days_ago = now - timedelta(days=7)
        tasks = Task.query.all()
        users = User.query.all()

        overdue_tasks = [
            task for task in tasks
            if task.due_date
            and task.due_date < now
            and task.status not in {'done', 'cancelled'}
        ]

        tasks_by_user = {}
        for task in tasks:
            if task.user_id is not None:
                tasks_by_user.setdefault(task.user_id, []).append(task)

        user_stats = []
        for user in users:
            user_tasks = tasks_by_user.get(user.id, [])
            completed = sum(task.status == 'done' for task in user_tasks)
            total = len(user_tasks)
            user_stats.append({
                'user_id': user.id,
                'user_name': user.name,
                'total_tasks': total,
                'completed_tasks': completed,
                'completion_rate': round((completed / total) * 100, 2) if total else 0,
            })

        return {
            'generated_at': str(now),
            'overview': {
                'total_tasks': len(tasks),
                'total_users': len(users),
                'total_categories': Category.query.count(),
            },
            'tasks_by_status': {
                status: sum(task.status == status for task in tasks)
                for status in ('pending', 'in_progress', 'done', 'cancelled')
            },
            'tasks_by_priority': {
                label: sum(task.priority == priority for task in tasks)
                for label, priority in (
                    ('critical', 1), ('high', 2), ('medium', 3), ('low', 4), ('minimal', 5)
                )
            },
            'overdue': {
                'count': len(overdue_tasks),
                'tasks': [
                    {
                        'id': task.id,
                        'title': task.title,
                        'due_date': str(task.due_date),
                        'days_overdue': (now - task.due_date).days,
                    }
                    for task in overdue_tasks
                ],
            },
            'recent_activity': {
                'tasks_created_last_7_days': sum(
                    task.created_at is not None and task.created_at >= seven_days_ago
                    for task in tasks
                ),
                'tasks_completed_last_7_days': sum(
                    task.status == 'done'
                    and task.updated_at is not None
                    and task.updated_at >= seven_days_ago
                    for task in tasks
                ),
            },
            'user_productivity': user_stats,
        }

    def user_report(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError('Usuário não encontrado', 404)

        tasks = Task.query.filter_by(user_id=user_id).all()
        now = utc_now_naive()
        counts = {
            status: sum(task.status == status for task in tasks)
            for status in ('done', 'pending', 'in_progress', 'cancelled')
        }
        overdue = sum(
            task.due_date is not None
            and task.due_date < now
            and task.status not in {'done', 'cancelled'}
            for task in tasks
        )
        total = len(tasks)

        return {
            'user': {'id': user.id, 'name': user.name, 'email': user.email},
            'statistics': {
                'total_tasks': total,
                **counts,
                'overdue': overdue,
                'high_priority': sum(task.priority <= 2 for task in tasks),
                'completion_rate': round((counts['done'] / total) * 100, 2) if total else 0,
            },
        }

    def list_categories(self):
        categories = Category.query.all()
        counts = dict(
            db.session.query(Task.category_id, db.func.count(Task.id))
            .filter(Task.category_id.isnot(None))
            .group_by(Task.category_id)
            .all()
        )
        result = []
        for category in categories:
            data = category.to_dict()
            data['task_count'] = counts.get(category.id, 0)
            result.append(data)
        return result

    def create_category(self, data):
        if not isinstance(data, dict) or not data:
            raise ServiceError('Dados inválidos')
        name = data.get('name')
        if not name:
            raise ServiceError('Nome é obrigatório')

        category = Category(
            name=name,
            description=data.get('description', ''),
            color=data.get('color', '#000000'),
        )
        try:
            db.session.add(category)
            db.session.commit()
            return category.to_dict()
        except Exception as error:
            db.session.rollback()
            raise ServiceError('Erro ao criar categoria', 500) from error

    def update_category(self, category_id, data):
        category = db.session.get(Category, category_id)
        if not category:
            raise ServiceError('Categoria não encontrada', 404)
        if not isinstance(data, dict):
            raise ServiceError('Dados inválidos')

        for field in ('name', 'description', 'color'):
            if field in data:
                setattr(category, field, data[field])
        try:
            db.session.commit()
            return category.to_dict()
        except Exception as error:
            db.session.rollback()
            raise ServiceError('Erro ao atualizar', 500) from error

    def delete_category(self, category_id):
        category = db.session.get(Category, category_id)
        if not category:
            raise ServiceError('Categoria não encontrada', 404)
        try:
            db.session.delete(category)
            db.session.commit()
            return {'message': 'Categoria deletada'}
        except Exception as error:
            db.session.rollback()
            raise ServiceError('Erro ao deletar', 500) from error
