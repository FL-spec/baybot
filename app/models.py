from . import db
from sqlalchemy import text, func
from datetime import datetime

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(10), nullable=False, unique=True)
    occupied = db.Column(db.Boolean, default=False)
    occupied_by = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='Available')
    
    # Add timestamp for conflict resolution
    updated_at = db.Column(db.DateTime, default=func.now(), onupdate=func.now())
    
    # Relationship to tasks
    tasks = db.relationship('Task', backref='room_ref', lazy=True, cascade='all, delete-orphan')

    def __init__(self, number=None, occupied=False, occupied_by=None, status='Available'):
        self.number = number
        self.occupied = occupied
        self.occupied_by = occupied_by
        self.status = status

    def __repr__(self):
        return f'<Room {self.number} - Status: {self.status} - Occupied: {self.occupied}>'
    
    @staticmethod
    def is_valid_room_number(room_number):
        """Validate room number format"""
        if not room_number or not room_number.strip():
            return False
        cleaned = room_number.strip().replace('-', '').replace('_', '')
        return cleaned.isalnum() and len(room_number.strip()) <= 10
    
    @staticmethod
    def room_exists(room_number):
        """Check if room exists in database"""
        return Room.query.filter_by(number=room_number.strip()).first() is not None
    
    def get_active_tasks_count(self):
        """Get count of active (non-completed) tasks for this room"""
        # Use separate filters to avoid typing issues
        tasks = Task.query.filter_by(room_number=self.number).all()
        return len([t for t in tasks if t.status != 'Completed'])
    
    def can_be_deleted(self):
        """Check if room can be safely deleted"""
        if self.occupied:
            return False, "Room is currently occupied"
        
        active_tasks = self.get_active_tasks_count()
        if active_tasks > 0:
            return False, f"Room has {active_tasks} active tasks"
        
        return True, "Room can be deleted"
    
    def update_status(self, new_status):
        """Safe status update with conflict detection"""
        try:
            self.status = new_status
            self.updated_at = func.now()
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            return False

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(255), nullable=False)
    room_number = db.Column(db.String(10), db.ForeignKey('room.number'), nullable=False)
    assigned_to = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    def __init__(self, description=None, room_number=None, assigned_to=None, status='Pending'):
        self.description = description
        self.room_number = room_number
        self.assigned_to = assigned_to
        # Auto-set status based on assignment
        if assigned_to and assigned_to.strip():
            self.status = 'In Progress'
        else:
            self.status = status

    def __repr__(self):
        return f'<Task {self.id} - {self.description} - {self.status}>'
    
    def assign_staff(self, staff_member):
        """Assign staff to task and update status"""
        if staff_member and staff_member.strip():
            self.assigned_to = staff_member.strip()
            if self.status == 'Pending':
                self.status = 'In Progress'
            return True
        return False
    
    def unassign_staff(self):
        """Remove staff assignment and set back to pending if in progress"""
        if self.status == 'In Progress':
            self.status = 'Pending'
        self.assigned_to = None
    
    @staticmethod
    def validate_task_data(description, room_number, assigned_to=None):
        """Validate task creation data"""
        errors = []
        
        # Validate description
        if not description or not description.strip():
            errors.append("Task description is required")
        elif len(description.strip()) > 255:
            errors.append("Task description is too long (max 255 characters)")
        
        # Validate room number
        if not room_number or not room_number.strip():
            errors.append("Room number is required")
        elif not Room.room_exists(room_number.strip()):
            errors.append(f"Room {room_number.strip()} does not exist")
        
        # Validate assigned staff
        if assigned_to and assigned_to.strip() and len(assigned_to.strip()) > 100:
            errors.append("Staff member name is too long (max 100 characters)")
        
        return errors
    
    @staticmethod
    def has_duplicate_task(description, room_number):
        """Check if a similar non-completed task exists for the room"""
        if not description or not room_number:
            return False
        # Use filter_by and then check in Python to avoid typing issues
        existing_tasks = Task.query.filter_by(
            room_number=room_number.strip(),
            description=description.strip()
        ).all()
        return any(task.status != 'Completed' for task in existing_tasks)
    
    def complete_task(self):
        """Mark task as completed with timestamp"""
        self.status = 'Completed'
        self.completed_at = datetime.utcnow()
    
    @staticmethod
    def get_valid_statuses():
        """Get list of valid task statuses"""
        return ['Pending', 'In Progress', 'Completed']