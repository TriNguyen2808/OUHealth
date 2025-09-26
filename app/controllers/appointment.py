from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from app import db
from app.models.appointment import Appointment

appointment_bp = Blueprint('appointment', __name__)

@appointment_bp.route('/book-appointment', methods=['GET'])
@login_required
def book_appointment():
    # Tạo danh sách các ngày trong 7 ngày tới (trừ ngày hiện tại)
    available_dates = []
    for i in range(1, 8):  # 7 ngày tới
        date = datetime.now().date() + timedelta(days=i)
        available_dates.append(date)
    
    # Danh sách các khung giờ khám
    time_slots = [
        '09:00', '09:30', '10:00', '10:30', '11:00', '11:30',
        '14:00', '14:30', '15:00', '15:30', '16:00', '16:30'
    ]
    
    return render_template('appointment/book.html', 
                         available_dates=available_dates,
                         time_slots=time_slots)

@appointment_bp.route('/check-slots', methods=['POST'])
@login_required
def check_slots():
    selected_date = request.json.get('date')
    
    # Lấy danh sách các slot đã được đặt trong ngày
    booked_slots = Appointment.query.filter_by(
        appointment_date=datetime.strptime(selected_date, '%Y-%m-%d').date()
    ).with_entities(Appointment.appointment_time).all()
    
    booked_slots = [slot[0] for slot in booked_slots]
    
    return jsonify({'booked_slots': booked_slots})

@appointment_bp.route('/book-appointment', methods=['POST'])
@login_required
def create_appointment():
    try:
        data = request.get_json()
        
        # Tạo appointment mới
        appointment = Appointment(
            patient_id=current_user.id,
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            date_of_birth=datetime.strptime(data.get('date_of_birth'), '%Y-%m-%d'),
            gender=data.get('gender'),
            email=data.get('email'),
            phone=data.get('phone'),
            address=data.get('address'),
            appointment_date=datetime.strptime(data.get('appointment_date'), '%Y-%m-%d'),
            appointment_time=data.get('appointment_time'),
            status='pending'
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Appointment booked successfully!'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400 