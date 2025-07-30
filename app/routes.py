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
    try:
        tasks = Task.query.all()
        rooms = Room.query.all()
        
        # Calculate dashboard statistics
        total_tasks = len(tasks)
        pending_tasks = len([t for t in tasks if t.status == 'Pending'])
        in_progress_tasks = len([t for t in tasks if t.status == 'In Progress'])
        completed_tasks = len([t for t in tasks if t.status == 'Completed'])
        
        total_rooms = len(rooms)
        occupied_rooms = len([r for r in rooms if r.occupied])
        available_rooms = len([r for r in rooms if not r.occupied and r.status == 'Available'])
        maintenance_rooms = len([r for r in rooms if r.status == 'Maintenance'])
        cleaning_rooms = len([r for r in rooms if r.status == 'Cleaning'])
        
        # Find rooms with pending tasks for alerts
        rooms_with_pending_tasks = []
        for room in rooms:
            pending_count = len([t for t in tasks if t.room_number == room.number and t.status == 'Pending'])
            if pending_count > 0:
                rooms_with_pending_tasks.append({
                    'room': room,
                    'pending_tasks': pending_count
                })
        
        dashboard_data = {
            'tasks': tasks,
            'rooms': rooms,
            'stats': {
                'total_tasks': total_tasks,
                'pending_tasks': pending_tasks,
                'in_progress_tasks': in_progress_tasks,
                'completed_tasks': completed_tasks,
                'total_rooms': total_rooms,
                'occupied_rooms': occupied_rooms,
                'available_rooms': available_rooms,
                'maintenance_rooms': maintenance_rooms,
                'cleaning_rooms': cleaning_rooms
            },
            'alerts': {
                'rooms_with_pending_tasks': rooms_with_pending_tasks
            }
        }
        
        return render_template('dashboard.html', **dashboard_data)
    except Exception as e:
        flash('Error loading dashboard data. Please check database connection.', 'error')
        return render_template('dashboard.html', tasks=[], rooms=[], stats={}, alerts={})

@main.route('/tasks', methods=['GET', 'POST'])
def manage_tasks():
    from app.models import Task, Room
    
    if request.method == 'POST':
        task_description = request.form.get('description')
        room_number = request.form.get('room_number')
        staff_member = request.form.get('assigned_to')
        
        # Use model validation
        validation_errors = Task.validate_task_data(task_description, room_number, staff_member)
        
        if validation_errors:
            for error in validation_errors:
                flash(error, 'error')
            return redirect(url_for('main.manage_tasks'))
        
        # Check for duplicate tasks
        if Task.has_duplicate_task(task_description, room_number):
            flash(f'A similar task already exists for room {room_number}!', 'error')
            return redirect(url_for('main.manage_tasks'))
        
        # Create new task - status will be auto-set based on assignment
        new_task = Task(
            description=task_description.strip() if task_description else '', 
            room_number=room_number.strip() if room_number else '', 
            assigned_to=staff_member.strip() if staff_member and staff_member.strip() else None
        )
        
        try:
            db.session.add(new_task)
            db.session.commit()
            if new_task.assigned_to:
                flash(f'Task added and assigned to {new_task.assigned_to}! Status: In Progress', 'success')
            else:
                flash('Task added successfully! Status: Pending', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding task: {str(e)}', 'error')
        
        return redirect(url_for('main.manage_tasks'))
    
    try:
        tasks = Task.query.order_by(Task.created_at.desc()).all()
        rooms = Room.query.order_by(Room.number).all()
        return render_template('tasks.html', tasks=tasks, rooms=rooms)
    except Exception as e:
        flash(f'Error loading tasks: {str(e)}', 'error')
        return render_template('tasks.html', tasks=[], rooms=[])

# Add new route for assigning staff to existing tasks
@main.route('/tasks/assign/<int:task_id>', methods=['POST'])
def assign_task(task_id):
    from app.models import Task
    
    task = Task.query.get_or_404(task_id)
    staff_member = request.form.get('assigned_to')
    
    if not staff_member or not staff_member.strip():
        flash('Staff member name is required!', 'error')
        return redirect(url_for('main.manage_tasks'))
    
    if task.status == 'Completed':
        flash('Cannot assign staff to completed tasks!', 'error')
        return redirect(url_for('main.manage_tasks'))
    
    try:
        old_status = task.status
        if task.assign_staff(staff_member):
            db.session.commit()
            # Only show one comprehensive message
            if old_status == 'Pending':
                flash(f'Task assigned to {staff_member} and status changed to In Progress!', 'success')
            else:
                flash(f'Task reassigned to {staff_member}!', 'success')
        else:
            flash('Error assigning staff to task!', 'error')
    except Exception as e:
        db.session.rollback()
        flash(f'Error assigning task: {str(e)}', 'error')
    
    return redirect(url_for('main.manage_tasks'))

# Add new route for unassigning staff
@main.route('/tasks/unassign/<int:task_id>')
def unassign_task(task_id):
    from app.models import Task
    
    task = Task.query.get_or_404(task_id)
    
    if task.status == 'Completed':
        flash('Cannot unassign staff from completed tasks!', 'error')
        return redirect(url_for('main.manage_tasks'))
    
    try:
        old_staff = task.assigned_to
        task.unassign_staff()
        db.session.commit()
        flash(f'Task unassigned from {old_staff} and status changed to Pending!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error unassigning task: {str(e)}', 'error')
    
    return redirect(url_for('main.manage_tasks'))

@main.route('/tasks/complete/<int:task_id>')
def complete_task(task_id):
    from app.models import Task
    
    task = Task.query.get_or_404(task_id)
    
    # Validation: Check if task is already completed
    if task.status == 'Completed':
        flash('Task is already completed!', 'warning')
        return redirect(url_for('main.manage_tasks'))
    
    try:
        task.complete_task()
        db.session.commit()
        flash('Task marked as completed!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error completing task: {str(e)}', 'error')
    
    return redirect(url_for('main.manage_tasks'))

@main.route('/tasks/delete/<int:task_id>')
def delete_task(task_id):
    from app.models import Task
    
    task = Task.query.get_or_404(task_id)
    
    try:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting task: {str(e)}', 'error')
    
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
        
        # Validation using model methods
        if not Room.is_valid_room_number(room_number):
            flash('Invalid room number! Must contain only letters, numbers, hyphens, and underscores (max 10 characters)', 'error')
            return redirect(url_for('main.create_room'))
        
        # Only strip if room_number is not None (already validated above)
        room_number_clean = room_number.strip() if room_number else ''
        
        # Check if room already exists
        if Room.room_exists(room_number_clean):
            flash('Room number already exists!', 'error')
            return redirect(url_for('main.create_room'))
        
        # Validate status
        valid_statuses = ['Available', 'Occupied', 'Maintenance', 'Cleaning']
        if status not in valid_statuses:
            flash('Invalid room status!', 'error')
            return redirect(url_for('main.create_room'))
        
        try:
            new_room = Room(
                number=room_number_clean,
                status=status,
                occupied=status == 'Occupied'
            )
            db.session.add(new_room)
            db.session.commit()
            flash('Room created successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating room: {str(e)}', 'error')
            return redirect(url_for('main.create_room'))
        
        return redirect(url_for('main.rooms_info'))
    
    return render_template('create_room.html')

@main.route('/rooms/update/<int:room_id>', methods=['POST'])
def update_room_availability(room_id):
    from app.models import Room, Task
    
    room = Room.query.get_or_404(room_id)
    new_status = request.form.get('status')
    occupied = request.form.get('occupied') == 'true'
    occupied_by = request.form.get('occupied_by')
    
    # Validation: Check if status is valid
    valid_statuses = ['Available', 'Occupied', 'Maintenance', 'Cleaning']
    if new_status not in valid_statuses:
        flash('Invalid room status!', 'error')
        return redirect(url_for('main.rooms_info'))
    
    # Validation: If room has pending tasks, warn before changing to certain statuses
    try:
        pending_tasks = Task.query.filter_by(room_number=room.number, status='Pending').count()
        if pending_tasks > 0 and new_status in ['Available', 'Occupied']:
            flash(f'Warning: Room {room.number} has {pending_tasks} pending tasks!', 'warning')
    except Exception as e:
        flash(f'Warning: Could not check pending tasks: {str(e)}', 'warning')
    
    # Business logic: Auto-set occupied based on status
    if new_status == 'Occupied':
        occupied = True
    elif new_status in ['Available', 'Maintenance', 'Cleaning']:
        occupied = False
        occupied_by = None
    
    try:
        room.status = new_status
        room.occupied = occupied
        room.occupied_by = occupied_by.strip() if occupied_by and occupied_by.strip() else None
        
        db.session.commit()
        flash('Room updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating room: {str(e)}', 'error')
    
    return redirect(url_for('main.rooms_info'))

@main.route('/rooms/delete/<int:room_id>')
def delete_room(room_id):
    from app.models import Room, Task
    
    room = Room.query.get_or_404(room_id)
    
    # Use model validation method
    can_delete, message = room.can_be_deleted()
    if not can_delete:
        flash(f'Cannot delete room {room.number}. {message}', 'error')
        return redirect(url_for('main.rooms_info'))
    
    try:
        # Delete all completed tasks for this room first
        completed_tasks = Task.query.filter_by(room_number=room.number, status='Completed').all()
        for task in completed_tasks:
            db.session.delete(task)
        
        # Delete the room
        db.session.delete(room)
        db.session.commit()
        flash(f'Room {room.number} deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting room: {str(e)}', 'error')
    
    return redirect(url_for('main.rooms_info'))