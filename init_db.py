from app import create_app, db
from app.models.medicine import Category, Medicine
from app.models.system_config import SystemConfig
from app.models.user import User
from app.models.appointment import Appointment
from mysql.connector import connect, Error
from config import Config

def init_db():
    # Tạo database nếu chưa tồn tại
    try:
        with connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            port=Config.MYSQL_PORT
        ) as connection:
            create_db_query = f"CREATE DATABASE IF NOT EXISTS {Config.MYSQL_DB}"
            with connection.cursor() as cursor:
                cursor.execute(create_db_query)
                print("Database created successfully!")
    except Error as e:
        print(f"Error creating database: {e}")
        return

    # Khởi tạo app và tạo tables
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

        # Thêm admin user nếu chưa có user nào
        if User.query.count() == 0:
            admin = User(
                username='admin',
                email='admin@example.com',
                first_name='Admin',
                last_name='User',
                user_type='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created!")

        if not SystemConfig.query.filter_by(key='daily_patient_limit').first():
            daily_patient_limit_config = SystemConfig(
                key='daily_patient_limit',
                value='40'
            )
            db.session.add(daily_patient_limit_config)
            db.session.commit()
            print("Configuration for daily_patient_limit added!")

        if not SystemConfig.query.filter_by(key='consultation_fee').first():
            daily_patient_limit_config = SystemConfig(
                key='consultation_fee',
                value='100000'
            )
            db.session.add(daily_patient_limit_config)
            db.session.commit()
            print("Configuration for consultation_fee added!")

        # Thêm một số danh mục thuốc mẫu
        categories = [
            'Thuốc giảm đau',
            'Thuốc kháng sinh',
            'Thuốc tim mạch',
            'Thuốc tiêu hóa',
            'Thuốc hạ huyết áp',
            'Thuốc trầm cảm',
            'Thuốc sinh lý',
            'Thuốc dạ dày',
            'Thuốc tuyến giáp',
            'Thuốc lợi tiểu',
            'Thuốc an thần'
        ]

        for category_name in categories:
            if not Category.query.filter_by(name=category_name).first():
                category = Category(name=category_name)
                db.session.add(category)
                db.session.commit()
                print(f"Category '{category_name}' added!")

        medicines_data = [
            {'name': 'Paracetamol', 'ingredients': 'Paracetamol', 'uses': 'Giảm đau, hạ sốt',
             'indications': 'Đau đầu, sốt',
             'contraindications': 'Bệnh gan nặng', 'dosage': '500mg', 'price': 10000, 'notes': 'Sử dụng khi cần',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc giảm đau'},

            {'name': 'Ibuprofen', 'ingredients': 'Ibuprofen', 'uses': 'Giảm đau, kháng viêm',
             'indications': 'Đau cơ, đau khớp',
             'contraindications': 'Loét dạ dày, bệnh thận', 'dosage': '200mg', 'price': 15000,
             'notes': 'Không sử dụng lâu dài', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc giảm đau'},

            {'name': 'Amoxicillin', 'ingredients': 'Amoxicillin', 'uses': 'Kháng khuẩn',
             'indications': 'Nhiễm trùng đường hô hấp',
             'contraindications': 'Quá mẫn cảm với penicillin', 'dosage': '500mg', 'price': 20000,
             'notes': 'Dùng theo chỉ định của bác sĩ', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc kháng sinh'},

            {'name': 'Ciprofloxacin', 'ingredients': 'Ciprofloxacin', 'uses': 'Kháng khuẩn, điều trị nhiễm trùng',
             'indications': 'Nhiễm trùng đường tiết niệu',
             'contraindications': 'Quá mẫn cảm với quinolone', 'dosage': '500mg', 'price': 25000,
             'notes': 'Có thể gây buồn nôn', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc kháng sinh'},

            {'name': 'Atenolol', 'ingredients': 'Atenolol', 'uses': 'Hạ huyết áp, điều trị bệnh tim mạch',
             'indications': 'Huyết áp cao',
             'contraindications': 'Bệnh thận', 'dosage': '50mg', 'price': 30000,
             'notes': 'Chỉ dùng khi có chỉ định bác sĩ', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc tim mạch'},

            {'name': 'Amlodipine', 'ingredients': 'Amlodipine', 'uses': 'Hạ huyết áp, điều trị đau ngực',
             'indications': 'Huyết áp cao, đau ngực',
             'contraindications': 'Bệnh gan', 'dosage': '5mg', 'price': 25000, 'notes': 'Không dùng khi có thai',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc tim mạch'},

            {'name': 'Lisinopril', 'ingredients': 'Lisinopril', 'uses': 'Hạ huyết áp',
             'indications': 'Huyết áp cao, suy tim',
             'contraindications': 'Phụ nữ có thai', 'dosage': '10mg', 'price': 20000, 'notes': 'Sử dụng theo chỉ định',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc tim mạch'},

            {'name': 'Omeprazole', 'ingredients': 'Omeprazole', 'uses': 'Điều trị trào ngược dạ dày thực quản',
             'indications': 'Loét dạ dày, trào ngược',
             'contraindications': 'Mẫn cảm với omeprazole', 'dosage': '20mg', 'price': 18000,
             'notes': 'Dùng trước bữa ăn', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc dạ dày'},

            {'name': 'Pantoprazole', 'ingredients': 'Pantoprazole', 'uses': 'Điều trị bệnh dạ dày',
             'indications': 'Loét dạ dày, viêm thực quản',
             'contraindications': 'Quá mẫn cảm với pantoprazole', 'dosage': '40mg', 'price': 22000,
             'notes': 'Sử dụng theo chỉ định', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc dạ dày'},

            {'name': 'Esomeprazole', 'ingredients': 'Esomeprazole', 'uses': 'Điều trị trào ngược dạ dày thực quản',
             'indications': 'Loét dạ dày',
             'contraindications': 'Phụ nữ có thai', 'dosage': '40mg', 'price': 24000, 'notes': 'Dùng vào buổi sáng',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc dạ dày'},

            {'name': 'Levothyroxine', 'ingredients': 'Levothyroxine', 'uses': 'Điều trị suy giáp',
             'indications': 'Thiếu hormone giáp',
             'contraindications': 'Bệnh tim', 'dosage': '100mcg', 'price': 35000, 'notes': 'Dùng theo chỉ định bác sĩ',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc tuyến giáp'},

            {'name': 'Methimazole', 'ingredients': 'Methimazole', 'uses': 'Điều trị cường giáp',
             'indications': 'Cường giáp, bướu giáp',
             'contraindications': 'Bệnh gan', 'dosage': '10mg', 'price': 30000, 'notes': 'Theo dõi chức năng gan',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc tuyến giáp'},

            {'name': 'Hydrochlorothiazide', 'ingredients': 'Hydrochlorothiazide', 'uses': 'Lợi tiểu',
             'indications': 'Tăng huyết áp, phù',
             'contraindications': 'Bệnh thận', 'dosage': '25mg', 'price': 20000, 'notes': 'Không dùng khi có thai',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc lợi tiểu'},

            {'name': 'Furosemide', 'ingredients': 'Furosemide', 'uses': 'Lợi tiểu', 'indications': 'Phù nề, suy tim',
             'contraindications': 'Bệnh gan nặng', 'dosage': '40mg', 'price': 22000, 'notes': 'Sử dụng theo chỉ định',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc lợi tiểu'},

            {'name': 'Spironolactone', 'ingredients': 'Spironolactone', 'uses': 'Lợi tiểu, chống tăng huyết áp',
             'indications': 'Suy tim, bệnh gan',
             'contraindications': 'Bệnh thận', 'dosage': '25mg', 'price': 25000, 'notes': 'Cần theo dõi nồng độ kali',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc lợi tiểu'},

            {'name': 'Lorazepam', 'ingredients': 'Lorazepam', 'uses': 'Giảm lo âu',
             'indications': 'Lo âu, rối loạn giấc ngủ',
             'contraindications': 'Rối loạn hô hấp', 'dosage': '1mg', 'price': 12000, 'notes': 'Dùng khi cần thiết',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc an thần'},

            {'name': 'Diazepam', 'ingredients': 'Diazepam', 'uses': 'An thần, giảm lo âu',
             'indications': 'Lo âu, co giật',
             'contraindications': 'Suy hô hấp', 'dosage': '5mg', 'price': 15000, 'notes': 'Có thể gây buồn ngủ',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc an thần'},

            {'name': 'Alprazolam', 'ingredients': 'Alprazolam', 'uses': 'Điều trị lo âu, trầm cảm',
             'indications': 'Rối loạn lo âu, trầm cảm',
             'contraindications': 'Lạm dụng thuốc', 'dosage': '0.5mg', 'price': 16000, 'notes': 'Cẩn thận khi lái xe',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc an thần'},

            {'name': 'Citalopram', 'ingredients': 'Citalopram', 'uses': 'Điều trị trầm cảm',
             'indications': 'Trầm cảm, lo âu',
             'contraindications': 'Mẫn cảm với thuốc', 'dosage': '20mg', 'price': 18000,
             'notes': 'Không dùng cho trẻ em', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc trầm cảm'},

            {'name': 'Fluoxetine', 'ingredients': 'Fluoxetine', 'uses': 'Điều trị trầm cảm',
             'indications': 'Trầm cảm, rối loạn ám ảnh cưỡng chế',
             'contraindications': 'Mẫn cảm với thuốc', 'dosage': '20mg', 'price': 20000, 'notes': 'Có thể gây buồn nôn',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc trầm cảm'},

            {'name': 'Sertraline', 'ingredients': 'Sertraline', 'uses': 'Điều trị trầm cảm, lo âu',
             'indications': 'Trầm cảm, rối loạn lo âu',
             'contraindications': 'Mẫn cảm với thuốc', 'dosage': '50mg', 'price': 22000,
             'notes': 'Dùng theo chỉ định bác sĩ', 'image_url': None,
             'unit': 'viên', 'category': 'Thuốc trầm cảm'},

            {'name': 'Tadalafil', 'ingredients': 'Tadalafil', 'uses': 'Điều trị rối loạn cương dương',
             'indications': 'Rối loạn cương dương',
             'contraindications': 'Bệnh tim mạch', 'dosage': '10mg', 'price': 35000, 'notes': 'Dùng trước khi quan hệ',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc sinh lý'},

            {'name': 'Sildenafil', 'ingredients': 'Sildenafil', 'uses': 'Điều trị rối loạn cương dương',
             'indications': 'Rối loạn cương dương',
             'contraindications': 'Bệnh tim', 'dosage': '50mg', 'price': 30000, 'notes': 'Dùng trước khi quan hệ',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc sinh lý'},

            {'name': 'Finasteride', 'ingredients': 'Finasteride', 'uses': 'Điều trị rụng tóc',
             'indications': 'Hói đầu ở nam giới',
             'contraindications': 'Phụ nữ có thai', 'dosage': '1mg', 'price': 40000, 'notes': 'Dùng lâu dài',
             'image_url': None,
             'unit': 'viên', 'category': 'Thuốc sinh lý'},
        ]
        for medicine_data in medicines_data:
            category = Category.query.filter_by(name=medicine_data['category']).first()
            if category and not Medicine.query.filter_by(name=medicine_data['name']).first():
                medicine = Medicine(
                    name=medicine_data['name'],
                    ingredients=medicine_data['ingredients'],
                    uses=medicine_data['uses'],
                    indications=medicine_data['indications'],
                    contraindications=medicine_data['contraindications'],
                    dosage=medicine_data['dosage'],
                    price=medicine_data['price'],  # Lưu giá trị số nguyên
                    notes=medicine_data['notes'],
                    image_url=medicine_data['image_url'],
                    unit=medicine_data['unit'],
                    category_id=category.id
                )
                db.session.add(medicine)
        db.session.commit()
        print("Medicines inserted successfully!")


if __name__ == '__main__':
    init_db()