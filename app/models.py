from app import db
from flask_login import UserMixin
from datetime import datetime


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    fio = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    login = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(20), nullable=False)

    requests_as_master = db.relationship('Request', foreign_keys='Request.master_id', backref='master')
    requests_as_client = db.relationship('Request', foreign_keys='Request.client_id', backref='client')


class Request(db.Model):
    __tablename__ = 'requests'

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, unique=True)
    number = db.Column(db.String(20), unique=True)
    start_date = db.Column(db.Date, nullable=False)
    climate_tech_type = db.Column(db.String(50), nullable=False)
    climate_tech_model = db.Column(db.String(100))
    problem_description = db.Column(db.Text, nullable=False)
    request_status = db.Column(db.String(30), default='Новая заявка')
    completion_date = db.Column(db.Date, nullable=True)
    repair_parts = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    master_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    client_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)