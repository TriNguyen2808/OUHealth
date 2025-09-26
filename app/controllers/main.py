from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.models.appointment import Appointment
from werkzeug.security import check_password_hash
from datetime import datetime
from app import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    return render_template('main/home.html')

@main_bp.route('/profile')
@login_required
def profile():
    return render_template('main/profile.html')

@main_bp.route('/staff')
@login_required
def staff():
    return render_template('main/staff.html')

@main_bp.route('/medicine')
@login_required
def medicine():
    return render_template('main/medicine.html')

@main_bp.route('/portal')
@login_required
def portal():
    appointments = Appointment.query.filter_by(user_id=current_user.id).all()
    return render_template('main/portal.html', appointments=appointments)

@main_bp.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    try:
        # Get form data
        data = request.get_json()
        # Update basic info
        current_user.first_name = data['first_name']
        current_user.last_name = data['last_name']
        current_user.email = data['email']
        current_user.phone = data['phone']
        current_user.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d') if data[
            'date_of_birth'] else None
        current_user.gender = data['gender']
        current_user.address = data['address']
        # Update role-specific info
        if current_user.is_doctor():
            current_user.specialization = data['specialization']
            current_user.license_number = data['license_number']

        db.session.commit()
        
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@main_bp.route('/update_password', methods=['POST'])
@login_required
def update_password():
    try:
        data = request.get_json()
        
        # Verify current password
        if not check_password_hash(current_user.password_hash, data['current_password']):
            return jsonify({'success': False, 'message': 'Current password is incorrect'})
        
        # Update password
        current_user.set_password(data['new_password'])
        db.session.commit()
        
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}) 