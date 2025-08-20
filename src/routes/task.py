from flask import Blueprint, request, jsonify
from src.models.user import db
from src.models.task import Task, ViewLog, Proxy
from datetime import datetime
import threading
import random

# Blueprint de tarefas
task_bp = Blueprint('task', __name__)

@task_bp.route('/tasks', methods=['POST'])
def create_task():
    """Cria uma nova tarefa de geração de visualizações"""
    try:
        data = request.get_json()

        # Validações básicas
        if not data.get('video_url'):
            return jsonify({'error': 'video_url is required'}), 400
        if not data.get('platform') or data['platform'] not in ['tiktok', 'kwai']:
            return jsonify({'error': 'platform must be either tiktok or kwai'}), 400
        if not data.get('target_views') or int(data['target_views']) <= 0:
            return jsonify({'error': 'target_views must be a positive integer'}), 400

        # Cria a tarefa
        task = Task(
            video_url=data['video_url'],
            platform=data['platform'],
            target_views=int(data['target_views'])
        )
        db.session.add(task)
        db.session.commit()

        # Processa em background dentro de app_context via wrapper
        from flask import current_app
        app_instance = current_app._get_current_object()
        threading.Thread(target=process_task_wrapper, args=(task.id, app_instance), daemon=True).start()

        return jsonify({'message': 'Task created successfully', 'task': task.to_dict()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Lista tarefas, com filtros opcionais"""
    try:
        status = request.args.get('status')
        platform = request.args.get('platform')

        query = Task.query
        if status:
            query = query.filter(Task.status == status)
        if platform:
            query = query.filter(Task.platform == platform)

        tasks = query.order_by(Task.created_at.desc()).all()
        return jsonify({'tasks': [t.to_dict() for t in tasks]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Busca uma tarefa pelo ID"""
    try:
        task = Task.query.get_or_404(task_id)
        view_logs = ViewLog.query.filter_by(task_id=task_id).order_by(ViewLog.created_at.desc()).all()
        return jsonify({'task': task.to_dict(), 'view_logs': [log.to_dict() for log in view_logs]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Exclui uma tarefa e seus logs"""
    try:
        task = Task.query.get_or_404(task_id)
        ViewLog.query.filter_by(task_id=task_id).delete()
        db.session.delete(task)
        db.session.commit()
        return jsonify({'message': 'Task deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@task_bp.route('/proxies', methods=['POST'])
def add_proxy():
    """Adiciona um proxy ao pool"""
    try:
        data = request.get_json()
        if not data.get('ip'):
            return jsonify({'error': 'ip is required'}), 400
        if not data.get('port'):
            return jsonify({'error': 'port is required'}), 400

        proxy = Proxy(
            ip=data['ip'],
            port=data['port'],
            username=data.get('username'),
            password=data.get('password'),
            proxy_type=data.get('proxy_type', 'http')
        )
        db.session.add(proxy)
        db.session.commit()
        return jsonify({'message': 'Proxy added successfully', 'proxy': proxy.to_dict()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@task_bp.route('/proxies', methods=['GET'])
def get_proxies():
    """Lista proxies"""
    try:
        proxies = Proxy.query.order_by(Proxy.created_at.desc()).all()
        return jsonify({'proxies': [p.to_dict() for p in proxies]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@task_bp.route('/proxies/<int:proxy_id>', methods=['DELETE'])
def delete_proxy(proxy_id):
    """Remove um proxy"""
    try:
        proxy = Proxy.query.get_or_404(proxy_id)
        db.session.delete(proxy)
        db.session.commit()
        return jsonify({'message': 'Proxy deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Wrapper para garantir app_context dentro da thread

def process_task_wrapper(task_id: int, app):
    with app.app_context():
        process_task(task_id)

def process_task(task_id: int):
    """Processa a tarefa gerando visualizações uma a uma"""
    try:
        import asyncio
        from src.automation.browser_manager import browser_manager

        task = Task.query.get(task_id)
        if not task:
            return False

        task.status = 'running'
        db.session.commit()

        successful_views = 0
        for _ in range(task.target_views):
            success = asyncio.run(browser_manager.generate_view(task_id, task.video_url, task.platform))
            if success:
                successful_views += 1
                task.completed_views = successful_views
                db.session.commit()
            # atraso aleatório entre visualizações
            asyncio.run(asyncio.sleep(random.uniform(5, 15)))

        task.status = 'completed'
        task.updated_at = datetime.utcnow()
        db.session.commit()
        return True
    except Exception as e:
        # tenta marcar como falha de forma resiliente
        try:
            task = Task.query.get(task_id)
            if task:
                task.status = 'failed'
                task.updated_at = datetime.utcnow()
                db.session.commit()
        except Exception:
            pass
        print(f"Error processing task {task_id}: {str(e)}")
        return False


