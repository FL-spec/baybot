from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired

class TaskForm(FlaskForm):
    task_name = StringField('Task Name', validators=[DataRequired()])
    room_number = StringField('Room Number', validators=[DataRequired()])
    staff_member = StringField('Staff Member', validators=[DataRequired()])
    status = SelectField('Status', choices=[('pending', 'Pending'), ('in_progress', 'In Progress'), ('completed', 'Completed')], validators=[DataRequired()])
    description = TextAreaField('Description')
    submit = SubmitField('Submit')

class RoomForm(FlaskForm):
    room_number = StringField('Room Number', validators=[DataRequired()])
    occupancy_status = SelectField('Occupancy Status', choices=[('occupied', 'Occupied'), ('vacant', 'Vacant')], validators=[DataRequired()])
    submit = SubmitField('Update Room Status')