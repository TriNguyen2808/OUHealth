from alembic.util import status
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models.appointment import Appointment
from datetime import datetime

from app.models.medicine import Category
from app.models.system_config import SystemConfig
from app.models.user import User, UserType
from flask_mail import Mail, Message
from app import db, mail

nurse_bp = Blueprint('nurse', __name__, url_prefix='/nurse')

@nurse_bp.route('/appointments', methods=['GET'])
@login_required
def appointments():
    if not current_user.is_nurse():
        return redirect(url_for('main.home'))

    # Lấy ngày từ query string để filter
    filter_date_str = request.args.get('date', default=datetime.now().date().strftime('%Y-%m-%d'), type=str)
    filter_date = datetime.strptime(filter_date_str, '%Y-%m-%d').date()

    # Lấy danh sách các cuộc hẹn của bệnh nhân
    page = request.args.get('page', 1, type=int)
    per_page = 10  # Số lượng cuộc hẹn trên mỗi trang
    appointments_query = Appointment.query.filter(
        Appointment.appointment_date == filter_date,
        Appointment.doctor_id.is_(None)
    )
    config = SystemConfig.query.filter_by(key='daily_patient_limit').first()
    daily_patient_limit = int(config.value)
    today_date = datetime.today().date()
    appointments_today = Appointment.query.filter_by(appointment_date=today_date).filter(
        Appointment.doctor_id.isnot(None)).count()
    remaining_appointments = max(daily_patient_limit - appointments_today, 0)
    # Correctly call paginate with the right parameters
    appointments_paginated = appointments_query.paginate(page=page, per_page=per_page, error_out=False)
    doctors = User.query.filter(User.user_type == UserType.DOCTOR).all()
    return render_template(
        'nurse/appointments.html',
        appointments=appointments_paginated,
        filter_date=filter_date,
        doctors=doctors,
        remaining_appointments=remaining_appointments
    )

@nurse_bp.route('/create_appointments', methods=['POST'])
@login_required
def create_appointments():
    all_selected_appointments = request.form.get('all_selected_appointments')
    selected_appointments = all_selected_appointments.split(",")
    # Lấy danh sách bác sĩ
    doctors = User.query.filter(User.user_type == UserType.DOCTOR).all()
    
    appointments_details = Appointment.query.filter(Appointment.id.in_(selected_appointments)).all()

    return render_template('nurse/allocate_appointments.html', selected_appointments=selected_appointments, doctors=doctors, appointments_details=appointments_details)


@nurse_bp.route('/api/allocate_selected_appointments', methods=['POST'])
@login_required
def api_allocate_selected_appointments():
    data = request.json
    allocations = data.get('allocations', [])

    config = SystemConfig.query.filter_by(key='daily_patient_limit').first()
    daily_patient_limit = int(config.value)
    today_date = datetime.today().date()
    appointments_today = Appointment.query.filter_by(appointment_date=today_date).filter(
        Appointment.doctor_id.isnot(None)).count()

    if appointments_today >= daily_patient_limit:
        return jsonify({
            'message': f'Error: Giới hạn mỗi ngày {daily_patient_limit} lịch khám được khám.'
        }), 400

    for allocation in allocations:
        appointment_id = allocation['appointment_id']
        doctor_id = allocation['doctor_id']

        # Cập nhật cơ sở dữ liệu với thông tin phân bổ
        appointment = Appointment.query.get(appointment_id)
        if appointment:
            appointment.doctor_id = doctor_id  # Giả sử bạn có trường doctor_id trong Appointment
            db.session.commit()  # Lưu thay đổi vào cơ sở dữ liệu

            # Gửi email cho bệnh nhân
            subject = "Thông báo phân bổ lịch khám"
            msg = Message(subject, recipients=[appointment.email])
            msg.body = f"Lịch khám của bạn đã được xác nhận vào lúc {appointment.appointment_time} ngày {appointment.appointment_date}."
            msg.html = render_template('email/notify_appointment.html', 
                                        first_name=appointment.first_name,
                                        last_name=appointment.last_name,
                                        appointment_date=appointment.appointment_date,
                                        appointment_time=appointment.appointment_time)
            mail.send(msg)  # Gửi email

        # Trả về phản hồi JSON
    return jsonify({
        'message': 'Phân bổ lịch khám thành công và email đã được gửi!'
    }), 200  # Trả về mã trạng thái 200 OK


@nurse_bp.route('/medicines', methods=['GET'])
@login_required
def medicines():
    categories = Category.query.all()  # Fetch all categories for the dropdown
    return render_template('nurse/medicines.html', categories=categories)