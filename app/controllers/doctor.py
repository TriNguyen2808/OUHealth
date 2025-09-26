from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models.appointment import Appointment
from app.models.medicine import Medicine, Category
from app.models.prescription import Prescription
from flask_mail import Mail, Message
from app import db, mail
from app.models.system_config import SystemConfig

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')

@doctor_bp.route('/patient-care', methods=['GET'])
@login_required
def patient_care():
    if not current_user.is_doctor():
        return redirect(url_for('main.home'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 10  # Số lượng cuộc hẹn trên mỗi trang
    # Lấy danh sách các cuộc hẹn được phân công cho bác sĩ
    appointments = Appointment.query.filter(
        Appointment.doctor_id == current_user.id, 
        Appointment.status == 'pending'
    ).order_by(
        Appointment.appointment_time.asc()
    )
    appointments_paginated = appointments.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('doctor/patient_care.html', appointments=appointments_paginated)


@doctor_bp.route('/invite_patient/<int:appointment_id>', methods=['POST'])
@login_required
def invite_patient(appointment_id):
    appointment = Appointment.query.get(appointment_id)
    return redirect(url_for('doctor.patient_care'))


@doctor_bp.route('/examine/<int:appointment_id>', methods=['GET'])
@login_required
def examine_patient(appointment_id):
    if not current_user.is_doctor():
        return redirect(url_for('main.home'))

    appointment = Appointment.query.get_or_404(appointment_id)

    return render_template('doctor/examine.html', appointment=appointment)


@doctor_bp.route('/search_medicines', methods=['GET'])
def search_medicines():
    search_query = request.args.get('search', '', type=str)
    if search_query == '':
        return jsonify({'error': 'No search query provided'}), 400

    # Tìm kiếm thuốc trong cơ sở dữ liệu
    medicines = Medicine.query.filter(Medicine.name.ilike(f'%{search_query}%')).limit(5).all()

    # Chuyển danh sách thuốc thành định dạng JSON
    medicine_list = [{
        'id': medicine.id,
        'name': medicine.name,
        'price': medicine.price,
        'ingredients': medicine.ingredients,
        'uses': medicine.uses,
        'indications': medicine.indications,
        'contraindications': medicine.contraindications,
        'dosage': medicine.dosage,
        'notes': medicine.notes,
        'image_url': medicine.image_url,
        'unit': medicine.unit,
        'category_id': medicine.category_id
    } for medicine in medicines]

    return jsonify(medicine_list)


@doctor_bp.route('/complete_exam/<int:appointment_id>', methods=['POST'])
@login_required
def complete_exam(appointment_id):
    if not current_user.is_doctor():
        return redirect(url_for('main.home'))

    appointment = Appointment.query.get_or_404(appointment_id)

    # Kiểm tra nếu cuộc hẹn đã hoàn thành, không thể cập nhật nữa
    if appointment.status == 'completed':
        return jsonify({"error": "This appointment has already been completed."}), 400
    consultation_fee = int(SystemConfig.query.filter_by(key='consultation_fee').first().value)
    # Lấy dữ liệu từ request
    data = request.get_json()
    symptoms = data.get('symptoms', '')
    diagnosis = data.get('diagnosis', '')
    total_amount = consultation_fee  # Tiền khám 100k
    prescriptions = data.get('prescriptions', [])  # Danh sách thuốc kê đơn

    # Cập nhật thông tin của appointment
    appointment.symptoms = symptoms
    appointment.diagnosis = diagnosis
    appointment.status = 'completed'  # Cập nhật trạng thái cuộc hẹn thành đã hoàn thành

    # Lưu danh sách thuốc kê đơn vào bảng prescriptions
    for prescription in prescriptions:
        medicine_id = prescription['id']
        price = prescription['price']
        quantity = prescription['quantity']
        total_amount += price * quantity
        new_prescription = Prescription(
            appointment_id=appointment.id,
            medicine_id=medicine_id,
            price=price,
            quantity=quantity
        )
        db.session.add(new_prescription)

    appointment.total_amount = total_amount
    try:
        # Commit vào DB
        db.session.commit()
        # Gửi email cho bệnh nhân
        subject = "Thông tin về lịch khám của bạn"
        msg = Message(subject, recipients=[appointment.email])
        msg.html = render_template('email/invoice_patient.html',
                                   first_name=appointment.first_name,
                                   last_name=appointment.last_name,
                                   diagnosis=appointment.diagnosis,
                                   symptoms=appointment.symptoms,
                                   medications=prescriptions,
                                   consultation_fee=consultation_fee,
                                   total_amount=total_amount,
                                   doctor_name=f"{current_user.first_name} {current_user.last_name}",
                                   specialty=current_user.specialization
                                   )
        mail.send(msg)  # Gửi email
        return jsonify({"message": "Appointment completed and prescription saved."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Error completing appointment", "message": str(e)}), 500

@doctor_bp.route('/medicines', methods=['GET'])
@login_required
def medicines():
    categories = Category.query.all()  # Fetch all categories for the dropdown
    return render_template('nurse/medicines.html', categories=categories)


@doctor_bp.route('/get_patient_history/<int:patient_id>', methods=['GET'])
@login_required
def get_patient_history(patient_id):
    try:
        # Truy vấn lịch sử khám bệnh của bệnh nhân từ cơ sở dữ liệu
        appointments = Appointment.query.filter_by(patient_id=patient_id, status='completed').all()

        # Chuyển đổi kết quả thành danh sách
        history = []
        for appointment in appointments:
            prescriptions = []
            for prescription in appointment.prescriptions:
                prescriptions.append({
                    'medicine_name': prescription.medicine.name,
                    'price': prescription.price,
                    'quantity': prescription.quantity
                })
            history.append({
                'appointment_date': appointment.appointment_date.strftime('%d/%m/%Y'),
                'appointment_time': appointment.appointment_time,
                'doctor_name': f'{appointment.doctor.first_name} {appointment.doctor.last_name}' if appointment.doctor else 'Chưa chỉ định',
                'symptoms': appointment.symptoms,
                'diagnosis': appointment.diagnosis,
                'total_amount': appointment.total_amount,
                'prescriptions': prescriptions
            })

        return jsonify(history)

    except Exception as e:
        return jsonify({'error': str(e)}), 500