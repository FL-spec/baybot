# Hotel Manager Dashboard

This project is a Flask-based web application designed to manage hotel operations, specifically focusing on task management and room occupancy. The application provides a modern and luxurious dashboard for hotel managers to streamline services and improve efficiency.

## Features

- **Task Management**: Assign tasks to staff members, track their status (pending, in progress, completed), and delete tasks as needed.
- **Room Occupancy Information**: View real-time information about room occupancy and status.
- **User-Friendly Interface**: A modern and simple design that enhances user experience.

## Project Structure

```
hotel-manager-dashboard
├── app
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   ├── forms.py
│   └── templates
│       ├── base.html
│       ├── dashboard.html
│       ├── tasks.html
│       └── rooms.html
├── static
│   ├── css
│   │   └── style.css
│   └── js
│       └── main.js
├── migrations
├── config.py
├── app.py
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/hotel-manager-dashboard.git
   cd hotel-manager-dashboard
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

4. Set up the database:
   ```
   flask db init
   flask db migrate
   flask db upgrade
   ```

## Usage

To run the application, execute the following command:
```
python app.py
```

Visit `http://127.0.0.1:5000` in your web browser to access the dashboard.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any improvements or features you would like to add.

## License

This project is licensed under the MIT License. See the LICENSE file for details.