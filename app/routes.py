from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db

main = Blueprint('main', __name__)


@main.route('/api/voice/tasks', methods=['POST'])
def create_voice_task():
    """Create a task from a voice/AI transcript pipeline.

    Expected JSON body:
      - description (string, required)
      - room_number (string|number, required)
      - assigned_to (string, optional)
      - auto_create_room (bool, optional; default True)
      - metadata (object, optional; accepted but currently not persisted)
    """
    from app.models import Task, Room

    data = request.get_json(silent=True) or {}
    description = (data.get('description') or '').strip()
    room_number = str(data.get('room_number') or '').strip()
    assigned_to = data.get('assigned_to')
    auto_create_room = data.get('auto_create_room', True)

    errors = []
    if not description:
        errors.append('Task description is required')
    elif len(description) > 255:
        errors.append('Task description is too long (max 255 characters)')

    if not Room.is_valid_room_number(room_number):
        errors.append('Valid room_number is required')

    if assigned_to is not None:
        assigned_to = str(assigned_to).strip() or None
        if assigned_to and len(assigned_to) > 100:
            errors.append('Staff member name is too long (max 100 characters)')

    if errors:
        return jsonify({'error': 'Validation failed', 'details': errors}), 400

    try:
        room = Room.query.filter_by(number=room_number).first()
        if not room:
            if not auto_create_room:
                return jsonify({'error': f'Room {room_number} does not exist'}), 404

            room = Room(number=room_number, status='Available', occupied=False)
            db.session.add(room)
            # Ensure the room exists for subsequent queries/constraints
            db.session.flush()

        if Task.has_duplicate_task(description, room_number):
            return jsonify({'error': 'Duplicate task for room', 'code': 'duplicate_task'}), 409

        new_task = Task(
            description=description,
            room_number=room_number,
            assigned_to=assigned_to,
        )

        db.session.add(new_task)
        db.session.commit()

        return jsonify({
            'success': True,
            'task_id': new_task.id,
            'room_number': new_task.room_number,
            'status': new_task.status,
            'created_at': new_task.created_at.isoformat(),
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create task', 'details': str(e)}), 500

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

@main.route('/create_room', methods=['GET', 'POST'])
def create_room():
    from app.models import Room
    
    if request.method == 'POST':
        room_number = request.form.get('room_number', '').strip()
        status = request.form.get('status', 'Available')
        occupied_by = request.form.get('occupied_by', '').strip()
        
        # Validation
        if not room_number:
            flash('Room number is required!', 'error')
            return render_template('create_room.html')
            
        if Room.room_exists(room_number):
            flash(f'Room {room_number} already exists!', 'error')
            return render_template('create_room.html')
        
        # Validate occupied status requirements
        if status == 'Occupied':
            if not occupied_by:
                flash('Guest name is required when room status is "Occupied"!', 'error')
                return render_template('create_room.html')
            occupied = True
        else:
            occupied = False
            occupied_by = None
        
        try:
            new_room = Room(
                number=room_number,
                status=status,
                occupied=occupied,
                occupied_by=occupied_by
            )
            db.session.add(new_room)
            db.session.commit()
            
            if occupied_by:
                flash(f'Room {room_number} created successfully and assigned to {occupied_by}!', 'success')
            else:
                flash(f'Room {room_number} created successfully!', 'success')
            
            return redirect(url_for('main.rooms_info'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating room: {str(e)}', 'error')
    
    return render_template('create_room.html')

@main.route('/rooms/update/<int:room_id>', methods=['POST'])
def update_room_availability(room_id):
    from app.models import Room, Task
    
    room = Room.query.get_or_404(room_id)
    new_status = request.form.get('status')
    occupied_by = request.form.get('occupied_by', '').strip()
    
    if not new_status:
        flash('Status is required!', 'error')
        return redirect(url_for('main.rooms_info'))
    
    # Validate occupied status requirements
    if new_status == 'Occupied':
        if not occupied_by:
            flash('Guest name is required when room status is "Occupied"!', 'error')
            return redirect(url_for('main.rooms_info'))
        occupied = True
    elif new_status in ['Available', 'Maintenance', 'Cleaning']:
        occupied = False
        occupied_by = None
    else:
        occupied = room.occupied  # Keep current occupied status for other statuses
    
    # Check for pending tasks when changing to maintenance
    if new_status == 'Maintenance':
        try:
            pending_tasks = Task.query.filter(
                Task.room_number == room.number,
                Task.status.in_(['Pending', 'In Progress'])
            ).count()
            
            if pending_tasks > 0:
                flash(f'Warning: Room {room.number} has {pending_tasks} pending task(s). Consider completing them first.', 'warning')
        except Exception as e:
            flash(f'Warning: Could not check pending tasks: {str(e)}', 'warning')
    
    try:
        old_status = room.status
        old_guest = room.occupied_by
        
        room.status = new_status
        room.occupied = occupied
        room.occupied_by = occupied_by
        
        db.session.commit()
        
        # Provide detailed feedback
        if new_status == 'Occupied' and occupied_by:
            if old_status != 'Occupied':
                flash(f'Room {room.number} is now occupied by {occupied_by}!', 'success')
            elif old_guest != occupied_by:
                flash(f'Room {room.number} guest updated from {old_guest or "Unknown"} to {occupied_by}!', 'success')
            else:
                flash(f'Room {room.number} status updated successfully!', 'success')
        elif old_status == 'Occupied' and new_status != 'Occupied':
            flash(f'Room {room.number} is now {new_status.lower()} (guest {old_guest} checked out)!', 'success')
        else:
            flash(f'Room {room.number} status updated to {new_status}!', 'success')
            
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