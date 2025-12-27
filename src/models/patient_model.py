from datetime import datetime
from src.extensions import db 


class Patient(db.Model):
    __tablename__ = 'patients'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_card = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    default_charges = db.Column(db.Float, default=0.0)
    free_visits_left = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    visits = db.relationship('Visit', backref='patient', cascade='all, delete-orphan', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'id_card': self.id_card,
            'name': self.name,
            'default_charges': self.default_charges,
            'free_visits_left': self.free_visits_left,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'total_visits': len(self.visits)
        }
    
    def __repr__(self):
        return f'<Patient {self.name} ({self.id_card})>'

class Visit(db.Model):
    __tablename__ = 'visits'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id', ondelete='CASCADE'), nullable=False)
    visit_type = db.Column(db.String(50), default='Free Visit')
    charges = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    visit_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):

        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'visit_type': self.visit_type,
            'charges': self.charges,
            'notes': self.notes,
            'visit_date': self.visit_date.isoformat() if self.visit_date else None
        }
    
    def __repr__(self):
        return f'<Visit {self.id} - {self.visit_type}>'