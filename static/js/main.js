document.addEventListener('DOMContentLoaded', function() {
    const taskForm = document.getElementById('task-form');
    const taskList = document.getElementById('task-list');
    const roomInfo = document.getElementById('room-info');

    // Function to fetch tasks from the server
    function fetchTasks() {
        fetch('/tasks')
            .then(response => response.json())
            .then(data => {
                taskList.innerHTML = '';
                data.forEach(task => {
                    const li = document.createElement('li');
                    li.textContent = `${task.description} - Room: ${task.room_number} - Status: ${task.status}`;
                    taskList.appendChild(li);
                });
            });
    }

    // Function to fetch room information
    function fetchRoomInfo() {
        fetch('/rooms')
            .then(response => response.json())
            .then(data => {
                roomInfo.innerHTML = '';
                data.forEach(room => {
                    const div = document.createElement('div');
                    div.textContent = `Room ${room.number} - Occupied: ${room.occupied ? 'Yes' : 'No'}`;
                    roomInfo.appendChild(div);
                });
            });
    }

    // Event listener for task form submission
    taskForm.addEventListener('submit', function(event) {
        event.preventDefault();
        const formData = new FormData(taskForm);
        fetch('/tasks', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            fetchTasks();
            taskForm.reset();
        });
    });

    // Initial fetch of tasks and room information
    fetchTasks();
    fetchRoomInfo();
});