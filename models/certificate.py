from extensions import db
from datetime import datetime

class Certificate(db.Model):
    __tablename__ = 'certificates'
    
    id = db.Column(db.Integer, primary_key=True)
    registration_id = db.Column(db.Integer, db.ForeignKey('registrations.id'))
    file_path = db.Column(db.String(200))
    date_issued = db.Column(db.DateTime, default=datetime.utcnow)
