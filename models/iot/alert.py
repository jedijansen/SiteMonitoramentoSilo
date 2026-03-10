from models.db import db
from datetime import datetime

class Alert(db.Model):
    __tablename__ = "alerts"
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(20))  # "temp" or "hum"
    message = db.Column(db.String(100))
    value = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
