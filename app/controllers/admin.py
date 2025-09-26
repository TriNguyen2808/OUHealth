from flask import Blueprint, render_template, redirect, url_for, request, jsonify
from flask_login import login_required, current_user

from app.models.medicine import Medicine, Category
from app.models.system_config import SystemConfig
from app.models.user import User
from app.models.appointment import Appointment
from datetime import datetime, timedelta
from sqlalchemy import func, case
from app import db


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if not current_user.is_admin():
        return redirect(url_for('main.home'))

    # Tổng số người dùng theo loại
    total_users = User.query.count()
    total_patients = User.query.filter_by(user_type='patient').count()
    total_doctors = User.query.filter_by(user_type='doctor').count()

    # Thống kê cuộc hẹn
    total_appointments = Appointment.query.count()
    pending_appointments = Appointment.query.filter_by(status='pending').count()
    completed_appointments = Appointment.query.filter_by(status='completed').count()
    
    # Cuộc hẹn trong 7 ngày tới
    today = datetime.now().date()
    next_week = today + timedelta(days=7)
    upcoming_appointments = Appointment.query.filter(
        Appointment.appointment_date.between(today, next_week)
    ).order_by(Appointment.appointment_date).limit(5).all()

    today = datetime.today()
    start_of_year = today.replace(month=1, day=1)  # Bắt đầu từ đầu năm

    # Truy vấn doanh thu theo tháng
    monthly_revenue = db.session.query(
        func.date_format(Appointment.appointment_date, '%Y-%m').label('month'),  # Lấy tháng và năm (Ví dụ: 2024-01)
        func.sum(Appointment.total_amount).label('total_revenue')  # Tổng doanh thu theo tháng
    ).filter(
        Appointment.appointment_date >= start_of_year  # Lọc theo năm bắt đầu từ đầu năm
    ).group_by(
        func.date_format(Appointment.appointment_date, '%Y-%m')  # Nhóm theo tháng và năm
    ).order_by(
        'month'  # Sắp xếp theo tháng
    ).all()

    # Danh sách tất cả các tháng trong năm (ví dụ: 2024-01, 2024-02, ..., 2024-12)
    all_months = [f"{today.year}-{str(month).zfill(2)}" for month in range(1, 13)]

    # Tạo từ kết quả truy vấn thành dictionary để dễ xử lý
    monthly_revenue_dict = {r.month: r.total_revenue if r.total_revenue is not None else 0 for r in monthly_revenue}

    # Tạo danh sách labels và dữ liệu doanh thu với giá trị 0 cho các tháng không có dữ liệu
    labels = []
    revenue_data = []

    for month in all_months:
        labels.append(month)
        revenue_data.append(float(monthly_revenue_dict.get(month, 0)))  # Nếu không có dữ liệu thì trả về 0

    # Kiểm tra kết quả
    print(labels, revenue_data)
    # Kiểm tra dữ liệu đã chuẩn bị
    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_patients=total_patients,
                           total_doctors=total_doctors,
                           total_appointments=total_appointments,
                           pending_appointments=pending_appointments,
                           completed_appointments=completed_appointments,
                           upcoming_appointments=upcoming_appointments,
                           revenue_data=revenue_data,
                           labels=labels,
                           )

@admin_bp.route('/medicines', methods=['GET'])
@login_required
def medicines():
    categories = Category.query.all()  # Fetch all categories for the dropdown
    return render_template('admin/medicines.html', categories=categories)

@admin_bp.route('/api/medicines', methods=['GET'])
@login_required
def api_medicines():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    medicines = Medicine.query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        'medicines': [{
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
        } for medicine in medicines.items],
        'total_pages': medicines.pages,
        'current_page': medicines.page
    })

@admin_bp.route('/api/medicines/add', methods=['POST'])
@login_required
def add_medicine():
    data = request.json
    new_medicine = Medicine(
        name=data['name'],
        ingredients=data['ingredients'],
        uses=data['uses'],
        indications=data['indications'],
        contraindications=data['contraindications'],
        dosage=data['dosage'],
        price=data['price'],
        notes=data.get('notes', ''),
        image_url=data.get('image_url', ''),
        unit=data['unit'],
        category_id=data['category_id']
    )
    db.session.add(new_medicine)
    db.session.commit()
    return jsonify({'message': 'Thêm thuốc thành công!', 'medicine_id': new_medicine.id}), 201

@admin_bp.route('/api/medicines/update/<int:id>', methods=['PUT'])
@login_required
def edit_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    data = request.json
    medicine.name = data['name']
    medicine.ingredients = data['ingredients']
    medicine.uses = data['uses']
    medicine.indications = data['indications']
    medicine.contraindications = data['contraindications']
    medicine.dosage = data['dosage']
    medicine.price = data['price']
    medicine.notes = data.get('notes', '')
    medicine.image_url = data.get('image_url', '')
    medicine.unit = data['unit']
    medicine.category_id = data['category_id']
    db.session.commit()
    return jsonify({'message': 'Cập nhật thuốc thành công!'})

@admin_bp.route('/api/medicines/delete/<int:id>', methods=['DELETE'])
@login_required
def delete_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    db.session.delete(medicine)
    db.session.commit()
    return jsonify({'message': 'Xóa thuốc thành công!'})

@admin_bp.route('/api/medicines/<int:id>', methods=['GET'])
@login_required
def get_medicine(id):
    medicine = Medicine.query.get(id)  # Fetch the medicine by ID
    if medicine is None:
        return jsonify({'message': 'Medicine not found'}), 404
    return jsonify({
        'id': medicine.id,
        'name': medicine.name,
        'ingredients': medicine.ingredients,
        'uses': medicine.uses,
        'indications': medicine.indications,
        'contraindications': medicine.contraindications,
        'dosage': medicine.dosage,
        'price': medicine.price,
        'notes': medicine.notes,
        'image_url': medicine.image_url,
        'unit': medicine.unit,
        'category_id': medicine.category_id
    })


@admin_bp.route('/system/config', methods=['GET', 'POST'])
@login_required
def system_config():
    daily_patient_limit_config = SystemConfig.query.filter_by(key='daily_patient_limit').first()
    consultation_fee_config = SystemConfig.query.filter_by(key='consultation_fee').first()

    if request.method == 'POST':
        new_daily_patient_limit = request.form.get('daily_patient_limit')
        new_consultation_fee = request.form.get('consultation_fee')

        if new_daily_patient_limit:
            daily_patient_limit_config.value = new_daily_patient_limit

        if new_consultation_fee:
            consultation_fee_config.value = new_consultation_fee

        db.session.commit()

        return redirect(url_for('admin.system_config'))

    return render_template('admin/system_config.html',
                           daily_patient_limit=daily_patient_limit_config.value,
                           consultation_fee=consultation_fee_config.value)