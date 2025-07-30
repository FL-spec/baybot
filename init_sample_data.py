#!/usr/bin/env python3
"""
Initialize the hotel management database with sample data and test validation rules.
"""

import os
import sys
from app import create_app, db
from app.models import Room, Task

def create_sample_data():
    """Create sample rooms and tasks with proper validation."""
    
    print("🏨 Initializing Hotel Management Database...")
    
    # Create sample rooms
    sample_rooms = [
        {'number': '101', 'status': 'Available'},
        {'number': '102', 'status': 'Occupied', 'occupied': True, 'occupied_by': 'John Smith'},
        {'number': '103', 'status': 'Cleaning'},
        {'number': '201', 'status': 'Available'},
        {'number': '202', 'status': 'Maintenance'},
        {'number': '301', 'status': 'Available'},
    ]
    
    print("\n📍 Creating sample rooms...")
    for room_data in sample_rooms:
        # Check if room already exists
        if not Room.room_exists(room_data['number']):
            room = Room(
                number=room_data['number'],
                status=room_data['status'],
                occupied=room_data.get('occupied', False),
                occupied_by=room_data.get('occupied_by')
            )
            db.session.add(room)
            print(f"✓ Created room {room_data['number']} - {room_data['status']}")
        else:
            print(f"⚠ Room {room_data['number']} already exists, skipping")
    
    db.session.commit()
    
    # Create sample tasks
    sample_tasks = [
        {'description': 'Clean bathroom', 'room_number': '101', 'assigned_to': 'Alice Johnson'},
        {'description': 'Replace towels', 'room_number': '103', 'assigned_to': 'Bob Wilson'},
        {'description': 'Fix air conditioning', 'room_number': '202', 'assigned_to': 'Mike Davis'},
        {'description': 'Vacuum carpet', 'room_number': '201'},  # Unassigned task
        {'description': 'Check minibar', 'room_number': '301', 'assigned_to': 'Sarah Brown'},
    ]
    
    print("\n📋 Creating sample tasks...")
    for task_data in sample_tasks:
        # Validate task data using model validation
        validation_errors = Task.validate_task_data(
            task_data['description'],
            task_data['room_number'],
            task_data.get('assigned_to')
        )
        
        if validation_errors:
            print(f"❌ Cannot create task '{task_data['description']}' for room {task_data['room_number']}: {', '.join(validation_errors)}")
            continue
        
        # Check for duplicates
        if Task.has_duplicate_task(task_data['description'], task_data['room_number']):
            print(f"⚠ Task '{task_data['description']}' already exists for room {task_data['room_number']}, skipping")
            continue
        
        task = Task(
            description=task_data['description'],
            room_number=task_data['room_number'],
            assigned_to=task_data.get('assigned_to'),
            status='Pending'
        )
        db.session.add(task)
        assigned_info = f" (assigned to {task_data['assigned_to']})" if task_data.get('assigned_to') else " (unassigned)"
        print(f"✓ Created task '{task_data['description']}' for room {task_data['room_number']}{assigned_info}")
    
    db.session.commit()

def test_validation_rules():
    """Test the validation rules to ensure they work correctly."""
    
    print("\n🔍 Testing validation rules...")
    
    # Test 1: Try to create a task for a non-existent room
    print("\n1. Testing task creation for non-existent room...")
    validation_errors = Task.validate_task_data("Clean room", "999", "Test Staff")
    if validation_errors:
        print(f"✓ Validation correctly blocked: {', '.join(validation_errors)}")
    else:
        print("❌ Validation failed - should have blocked task for non-existent room")
    
    # Test 2: Try to create duplicate task
    print("\n2. Testing duplicate task detection...")
    if Task.has_duplicate_task("Clean bathroom", "101"):
        print("✓ Duplicate detection working correctly")
    else:
        print("❌ Duplicate detection failed")
    
    # Test 3: Test room deletion validation
    print("\n3. Testing room deletion validation...")
    room_with_tasks = Room.query.filter_by(number='101').first()
    if room_with_tasks:
        can_delete, message = room_with_tasks.can_be_deleted()
        if not can_delete:
            print(f"✓ Room deletion correctly blocked: {message}")
        else:
            print("❌ Room deletion validation failed")
    
    # Test 4: Test invalid room number format
    print("\n4. Testing room number format validation...")
    if not Room.is_valid_room_number("invalid@room#"):
        print("✓ Room number format validation working correctly")
    else:
        print("❌ Room number format validation failed")
    
    # Test 5: Show room statistics
    print("\n5. Room and task statistics...")
    total_rooms = Room.query.count()
    total_tasks = Task.query.count()
    pending_tasks = Task.query.filter_by(status='Pending').count()
    
    print(f"📊 Total rooms: {total_rooms}")
    print(f"📊 Total tasks: {total_tasks}")
    print(f"📊 Pending tasks: {pending_tasks}")
    
    # Show rooms with tasks
    print("\n📋 Rooms with active tasks:")
    for room in Room.query.all():
        active_tasks = room.get_active_tasks_count()
        if active_tasks > 0:
            print(f"   Room {room.number}: {active_tasks} active task(s)")

def main():
    """Main function to initialize and test the database."""
    
    # Create Flask app
    app = create_app('development')
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create sample data
        create_sample_data()
        
        # Test validation rules
        test_validation_rules()
        
        print("\n🎉 Database initialization completed successfully!")
        print("\n📝 Validation rules implemented:")
        print("   ✓ Cannot assign tasks to non-existent rooms")
        print("   ✓ Cannot create duplicate tasks for the same room")
        print("   ✓ Cannot delete rooms with active tasks or occupied rooms")
        print("   ✓ Room numbers must be valid format (alphanumeric, hyphens, underscores)")
        print("   ✓ Task descriptions and room numbers are required")
        print("   ✓ Foreign key relationships ensure data integrity")
        print("   ✓ Timestamps track when tasks and rooms are created/completed")

if __name__ == '__main__':
    main()
