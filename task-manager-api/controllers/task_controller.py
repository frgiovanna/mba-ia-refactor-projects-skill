from datetime import datetime
from sqlalchemy.orm import selectinload
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.time import utcnow


class TaskController:
    """Task query and summary use cases shared by HTTP routes."""

    @staticmethod
    def list_tasks(limit=100):
        result = []
        tasks = Task.query.options(selectinload(Task.user), selectinload(Task.category)).limit(limit).all()
        for task in tasks:
            item = task.to_dict()
            item['overdue'] = task.is_overdue()
            item['user_name'] = task.user.name if task.user else None
            item['category_name'] = task.category.name if task.category else None
            result.append(item)
        return result

    @staticmethod
    def task_stats():
        total = Task.query.count()
        counts = {status: Task.query.filter_by(status=status).count()
                  for status in ('pending', 'in_progress', 'done', 'cancelled')}
        overdue = Task.query.filter(Task.due_date < utcnow(), Task.status.notin_(('done', 'cancelled'))).count()
        return {'total': total, **counts, 'overdue': overdue,
                'completion_rate': round(counts['done'] / total * 100, 2) if total else 0}

    @staticmethod
    def get_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return {'error': 'Task não encontrada'}, 404
        result = task.to_dict()
        result['overdue'] = task.is_overdue()
        return result, 200

    @staticmethod
    def create_task(data):
        if not isinstance(data, dict):
            return {'error': 'Dados inválidos'}, 400
        title = data.get('title')
        if not isinstance(title, str) or len(title.strip()) < 3:
            return {'error': 'Título muito curto'}, 400
        if len(title) > 200:
            return {'error': 'Título muito longo'}, 400
        status = data.get('status', 'pending')
        priority = data.get('priority', 3)
        if status not in ('pending', 'in_progress', 'done', 'cancelled'):
            return {'error': 'Status inválido'}, 400
        if not isinstance(priority, int) or not 1 <= priority <= 5:
            return {'error': 'Prioridade deve ser entre 1 e 5'}, 400
        user_id, category_id = data.get('user_id'), data.get('category_id')
        if user_id and not db.session.get(User, user_id):
            return {'error': 'Usuário não encontrado'}, 404
        if category_id and not db.session.get(Category, category_id):
            return {'error': 'Categoria não encontrada'}, 404
        due_date = None
        if data.get('due_date'):
            try:
                due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
            except (TypeError, ValueError):
                return {'error': 'Formato de data inválido. Use YYYY-MM-DD'}, 400
        tags = data.get('tags')
        if isinstance(tags, list) and not all(isinstance(tag, str) for tag in tags):
            return {'error': 'Tags inválidas'}, 400
        task = Task(title=title.strip(), description=data.get('description', ''), status=status,
                    priority=priority, user_id=user_id, category_id=category_id, due_date=due_date,
                    tags=','.join(tags) if isinstance(tags, list) else tags)
        try:
            db.session.add(task)
            db.session.commit()
            return task.to_dict(), 201
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def update_task(task_id, data):
        task = db.session.get(Task, task_id)
        if not task:
            return {'error': 'Task não encontrada'}, 404
        if not isinstance(data, dict):
            return {'error': 'Dados inválidos'}, 400
        updates = {}
        if 'title' in data:
            title = data['title']
            if not isinstance(title, str) or len(title.strip()) < 3:
                return {'error': 'Título muito curto'}, 400
            if len(title) > 200:
                return {'error': 'Título muito longo'}, 400
            updates['title'] = title.strip()
        if 'status' in data:
            if data['status'] not in ('pending', 'in_progress', 'done', 'cancelled'):
                return {'error': 'Status inválido'}, 400
            updates['status'] = data['status']
        if 'priority' in data:
            if not isinstance(data['priority'], int) or not 1 <= data['priority'] <= 5:
                return {'error': 'Prioridade deve ser entre 1 e 5'}, 400
            updates['priority'] = data['priority']
        for key, model, message in (('user_id', User, 'Usuário não encontrado'),
                                    ('category_id', Category, 'Categoria não encontrada')):
            if key in data:
                if data[key] and not db.session.get(model, data[key]):
                    return {'error': message}, 404
                updates[key] = data[key]
        if 'due_date' in data:
            try:
                updates['due_date'] = datetime.strptime(data['due_date'], '%Y-%m-%d') if data['due_date'] else None
            except (TypeError, ValueError):
                return {'error': 'Formato de data inválido'}, 400
        if 'tags' in data:
            tags = data['tags']
            if isinstance(tags, list) and not all(isinstance(tag, str) for tag in tags):
                return {'error': 'Tags inválidas'}, 400
            updates['tags'] = ','.join(tags) if isinstance(tags, list) else tags
        if 'description' in data:
            updates['description'] = data['description']
        for key, value in updates.items():
            setattr(task, key, value)
        task.updated_at = utcnow()
        try:
            db.session.commit()
            return task.to_dict(), 200
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def delete_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return {'error': 'Task não encontrada'}, 404
        try:
            db.session.delete(task)
            db.session.commit()
            return {'message': 'Task deletada com sucesso'}, 200
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def search_tasks(params):
        query = Task.query
        text = params.get('q', '')
        status = params.get('status', '')
        if text:
            escaped = text.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
            query = query.filter(db.or_(Task.title.like(f'%{escaped}%', escape='\\'),
                                        Task.description.like(f'%{escaped}%', escape='\\')))
        if status:
            if status not in ('pending', 'in_progress', 'done', 'cancelled'):
                return {'error': 'Status inválido'}, 400
            query = query.filter(Task.status == status)
        try:
            for key, column in (('priority', Task.priority), ('user_id', Task.user_id)):
                if params.get(key):
                    query = query.filter(column == int(params[key]))
        except (TypeError, ValueError):
            return {'error': 'Parâmetros inválidos'}, 400
        return [task.to_dict() for task in query.limit(100).all()], 200
