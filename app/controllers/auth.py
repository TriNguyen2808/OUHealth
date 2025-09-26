from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from app.models.user import User, UserType
from app import db
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        
        # Kiểm tra user tồn tại
        if User.query.filter_by(username=data['username']).first():
            return jsonify({
                'success': False,
                'message': 'Username already exists'
            }), 400

        if User.query.filter_by(email=data['email']).first():
            return jsonify({
                'success': False,
                'message': 'Email already exists'
            }), 400

        try:
            # Validate user_type
            if data['user_type'] not in [UserType.PATIENT, UserType.NURSE, UserType.DOCTOR]:
                return jsonify({
                    'success': False,
                    'message': 'Invalid user type'
                }), 400

            # Tạo user mới
            new_user = User(
                username=data['username'],
                email=data['email'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                user_type=data['user_type'],
                date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d') if data.get('date_of_birth') else None,
                gender=data['gender'],
                phone=data['phone'],
                address=data['address']
            )
            
            # Thêm thông tin cho bác sĩ
            if data['user_type'] == UserType.DOCTOR:
                if not data.get('specialization') or not data.get('license_number'):
                    return jsonify({
                        'success': False,
                        'message': 'Specialization and license number are required for doctors'
                    }), 400
                new_user.specialization = data['specialization']
                new_user.license_number = data['license_number']

            
            new_user.set_password(data['password'])
            db.session.add(new_user)
            db.session.commit()

            return jsonify({
                'success': True,
                'message': 'Registration successful! Please login.'
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500

    return render_template('auth/signup.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('auth/login.html')
    
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        remember = data.get('remember_me', False)

        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            
            # Kiểm tra nếu là admin thì chuyển sang trang admin dashboard
            if user.is_admin():
                next_page = url_for('admin.dashboard')
            else:
                next_page = request.args.get('next', url_for('main.home'))
                
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'next': next_page
            })
        
        return jsonify({
            'success': False,
            'message': 'Invalid username or password'
        }), 401

    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('main.home')) 