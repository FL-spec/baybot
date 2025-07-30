from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db

main = Blueprint('main', __name__)

@main.route('/health')
def health_check():
    """Health check endpoint for Railway."""
    try:
        # Test database connection
        from app.models import Room
        Room.query.first()
        return jsonify({
            'status': 'healthy',
            'service': 'hotel-manager-dashboard',
            'database': 'connected'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'service': 'hotel-manager-dashboard',
            'database': 'disconnected',
            'error': str(e)
        }), 503

@main.route('/')
def dashboard():
    from app.models import Task, Room
    tasks = Task.query.all()
    rooms = Room.query.all()
    return render_template('dashboard.html', tasks=tasks, rooms=rooms)

@main.route('/tasks', methods=['GET', 'POST'])
def manage_tasks():
    from app.models import Task
    
    if request.method == 'POST':
        task_description = request.form.get('description')
        room_number = request.form.get('room_number')
        staff_member = request.form.get('assigned_to')  # This can be empty now
        
        new_task = Task(
            description=task_description, 
            room_number=room_number, 
            assigned_to=staff_member if staff_member else None,  # Allow None
            status='Pending'
        )
        db.session.add(new_task)
        db.session.commit()
        flash('Task added successfully!', 'success')
        return redirect(url_for('main.manage_tasks'))
    
    tasks = Task.query.all()
    return render_template('tasks.html', tasks=tasks)

@main.route('/tasks/complete/<int:task_id>')
def complete_task(task_id):
    from app.models import Task
    
    task = Task.query.get_or_404(task_id)
    task.status = 'Completed'
    db.session.commit()
    flash('Task marked as completed!', 'success')
    return redirect(url_for('main.manage_tasks'))

@main.route('/tasks/delete/<int:task_id>')
def delete_task(task_id):
    from app.models import Task
    
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted successfully!', 'success')
    return redirect(url_for('main.manage_tasks'))

@main.route('/rooms')
def rooms_info():
    from app.models import Room
    rooms = Room.query.all()
    return render_template('rooms.html', rooms=rooms)

@main.route('/rooms/create', methods=['GET', 'POST'])
def create_room():
    from app.models import Room
    
    if request.method == 'POST':
        room_number = request.form.get('room_number')
        status = request.form.get('status', 'Available')
        
        # Check if room already exists
        existing_room = Room.query.filter_by(number=room_number).first()
        if existing_room:
            flash('Room number already exists!', 'error')
            return redirect(url_for('main.create_room'))
        
        new_room = Room(
            number=room_number,
            status=status,
            occupied=False
        )
        db.session.add(new_room)
        db.session.commit()
        flash('Room created successfully!', 'success')
        return redirect(url_for('main.rooms_info'))
    
    return render_template('create_room.html')

@main.route('/rooms/update/<int:room_id>', methods=['POST'])
def update_room_availability(room_id):
    from app.models import Room
    
    room = Room.query.get_or_404(room_id)
    room.status = request.form.get('status')
    room.occupied = request.form.get('occupied') == 'true'
    room.occupied_by = request.form.get('occupied_by') if room.occupied else None
    
    db.session.commit()
    flash('Room updated successfully!', 'success')
    return redirect(url_for('main.rooms_info'))