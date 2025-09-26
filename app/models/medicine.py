from app import db

class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Tên danh mục

    def __repr__(self):
        return f'<Category {self.name}>' 
    
class Medicine(db.Model):
    __tablename__ = 'medicines'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Tên thuốc
    ingredients = db.Column(db.Text, nullable=False)  # Thành phần
    uses = db.Column(db.Text, nullable=False)  # Công dụng
    indications = db.Column(db.Text, nullable=False)  # Chỉ định
    contraindications = db.Column(db.Text, nullable=False)  # Chống chỉ định
    dosage = db.Column(db.String(100), nullable=False)  # Liều dùng
    price = db.Column(db.Float, nullable=False)  # Giá
    notes = db.Column(db.Text)  # Ghi chú
    image_url = db.Column(db.String(255))  # Hình ảnh
    unit = db.Column(db.String(50), nullable=False)  # Đơn vị thuốc (viên, chai, vĩ)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)  # Phân loại thuốc

    category = db.relationship('Category', backref=db.backref('medicines', lazy=True))

    def __repr__(self):
        return f'<Medicine {self.name}>' 