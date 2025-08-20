from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    video_url = db.Column(db.String(500), nullable=False)
    platform = db.Column(db.String(20), nullable=False)  # 'tiktok' or 'kwai'
    target_views = db.Column(db.Integer, nullable=False)
    completed_views = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'running', 'completed', 'failed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Task {self.id}: {self.video_url}>'

    def to_dict(self):
        return {
            'id': self.id,
            'video_url': self.video_url,
            'platform': self.platform,
            'target_views': self.target_views,
            'completed_views': self.completed_views,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ViewLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    proxy_ip = db.Column(db.String(50))
    user_agent = db.Column(db.String(500))
    view_duration = db.Column(db.Integer)  # in seconds
    success = db.Column(db.Boolean, default=False)
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ViewLog {self.id}: Task {self.task_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'proxy_ip': self.proxy_ip,
            'user_agent': self.user_agent,
            'view_duration': self.view_duration,
            'success': self.success,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Proxy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip = db.Column(db.String(50), nullable=False)
    port = db.Column(db.Integer, nullable=False)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))
    proxy_type = db.Column(db.String(20), default='http')  # 'http', 'socks5'
    is_active = db.Column(db.Boolean, default=True)
    last_used = db.Column(db.DateTime)
    success_rate = db.Column(db.Float, default=1.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Proxy {self.ip}:{self.port}>'

    def to_dict(self):
        return {
            'id': self.id,
            'ip': self.ip,
            'port': self.port,
            'username': self.username,
            'proxy_type': self.proxy_type,
            'is_active': self.is_active,
            'last_used': self.last_used.isoformat() if self.last_used else None,
            'success_rate': self.success_rate,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

