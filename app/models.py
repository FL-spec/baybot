from . import db

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(255), nullable=False)
    room_number = db.Column(db.String(10), nullable=False)
    assigned_to = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Pending')

    def __init__(self, description=None, room_number=None, assigned_to=None, status='Pending'):
        self.description = description
        self.room_number = room_number
        self.assigned_to = assigned_to
        self.status = status

    def __repr__(self):
        return f'<Task {self.id} - {self.description} - {self.status}>'

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(10), nullable=False, unique=True)
    occupied = db.Column(db.Boolean, default=False)
    occupied_by = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='Available')

    def __init__(self, number=None, occupied=False, occupied_by=None, status='Available'):
        self.number = number
        self.occupied = occupied
        self.occupied_by = occupied_by
        self.status = status

    def __repr__(self):
        return f'<Room {self.number} - Occupied: {self.occupied}>'