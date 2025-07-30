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
    if (taskForm) {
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
    }

    // Initial fetch of tasks and room information
    if (taskList) fetchTasks();
    if (roomInfo) fetchRoomInfo();
    
    // Initialize dashboard charts if on dashboard page
    const statsContainer = document.getElementById('stats-charts');
    if (statsContainer) {
        renderDashboardCharts();
    }
    
    // Add loading indicators for data operations
    document.querySelectorAll('.data-action').forEach(button => {
        button.addEventListener('click', function() {
            this.classList.add('loading');
            // Remove loading class after operation completes (typically in the fetch callback)
            setTimeout(() => this.classList.remove('loading'), 1000);
        });
    });
});

// Dashboard chart rendering function
function renderDashboardCharts() {
    // Render task status distribution chart
    const taskCanvas = document.getElementById('task-status-chart');
    if (taskCanvas && window.Chart) {
        const taskStats = JSON.parse(taskCanvas.getAttribute('data-stats'));
        new Chart(taskCanvas, {
            type: 'doughnut',
            data: {
                labels: ['Pending', 'In Progress', 'Completed'],
                datasets: [{
                    data: [
                        taskStats.pending_tasks || 0,
                        taskStats.in_progress_tasks || 0,
                        taskStats.completed_tasks || 0
                    ],
                    backgroundColor: [
                        '#ed8936', // warning orange
                        '#3182ce', // info blue
                        '#38a169', // success green
                    ],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutoutPercentage: 75,
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        fontFamily: "'Inter', sans-serif",
                        fontSize: 12
                    }
                },
                animation: {
                    animateRotate: true,
                    animateScale: true
                }
            }
        });
    }
    
    // Render room status chart
    const roomCanvas = document.getElementById('room-status-chart');
    if (roomCanvas && window.Chart) {
        const roomStats = JSON.parse(roomCanvas.getAttribute('data-stats'));
        new Chart(roomCanvas, {
            type: 'doughnut',
            data: {
                labels: ['Available', 'Occupied', 'Maintenance', 'Cleaning'],
                datasets: [{
                    data: [
                        roomStats.available_rooms || 0,
                        roomStats.occupied_rooms || 0,
                        roomStats.maintenance_rooms || 0,
                        roomStats.cleaning_rooms || 0
                    ],
                    backgroundColor: [
                        '#38a169', // success green
                        '#e53e3e', // danger red
                        '#ed8936', // warning orange
                        '#3182ce', // info blue
                    ],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutoutPercentage: 75,
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        fontFamily: "'Inter', sans-serif",
                        fontSize: 12
                    }
                },
                animation: {
                    animateRotate: true,
                    animateScale: true
                }
            }
        });
    }
}