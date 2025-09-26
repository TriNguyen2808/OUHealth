from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class UserType:
    PATIENT = 'patient'
    NURSE = 'nurse'
    DOCTOR = 'doctor'
    ADMIN = 'admin'

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)
    
    # Thông tin bổ sung cho bác sĩ
    specialization = db.Column(db.String(100), nullable=True)
    license_number = db.Column(db.String(50), nullable=True)
    
    # Thông tin bổ sung cho bệnh nhân
    date_of_birth = db.Column(db.Date, nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.Text, nullable=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_doctor(self):
        return self.user_type == UserType.DOCTOR
    
    def is_nurse(self):
        return self.user_type == UserType.NURSE
    
    def is_patient(self):
        return self.user_type == UserType.PATIENT
        
    def is_admin(self):
        return self.user_type == UserType.ADMIN 