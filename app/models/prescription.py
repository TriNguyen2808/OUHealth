from app import db

class Prescription(db.Model):
    __tablename__ = 'prescriptions'
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    appointment = db.relationship('Appointment', backref=db.backref('prescriptions', lazy=True))
    medicine = db.relationship('Medicine', backref=db.backref('prescriptions', lazy=True))