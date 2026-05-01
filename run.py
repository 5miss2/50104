from app import create_app, db
from app.models import User, Country, VisaType, MaterialChecklist

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Country': Country,
        'VisaType': VisaType,
        'MaterialChecklist': MaterialChecklist
    }

@app.cli.command()
def initdb():
    """Initialize the database with sample data."""
    db.create_all()
    
    if User.query.count() == 0:
        admin = User(
            username='admin',
            email='admin@visa.com',
            role='admin',
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        manager = User(
            username='manager',
            email='manager@visa.com',
            role='manager',
            is_active=True
        )
        manager.set_password('manager123')
        db.session.add(manager)
        
        staff = User(
            username='staff',
            email='staff@visa.com',
            role='staff',
            is_active=True
        )
        staff.set_password('staff123')
        db.session.add(staff)
        
        print('默认用户已创建:')
        print('  管理员: admin / admin123')
        print('  经理: manager / manager123')
        print('  员工: staff / staff123')
    
    if Country.query.count() == 0:
        countries = [
            ('JP', '日本', 'Japan', '亚洲'),
            ('KR', '韩国', 'Korea', '亚洲'),
            ('US', '美国', 'United States', '北美洲'),
            ('GB', '英国', 'United Kingdom', '欧洲'),
            ('DE', '德国', 'Germany', '欧洲'),
            ('FR', '法国', 'France', '欧洲'),
            ('IT', '意大利', 'Italy', '欧洲'),
            ('ES', '西班牙', 'Spain', '欧洲'),
            ('AU', '澳大利亚', 'Australia', '大洋洲'),
            ('CA', '加拿大', 'Canada', '北美洲'),
            ('NZ', '新西兰', 'New Zealand', '大洋洲'),
            ('SG', '新加坡', 'Singapore', '亚洲'),
            ('MY', '马来西亚', 'Malaysia', '亚洲'),
            ('TH', '泰国', 'Thailand', '亚洲'),
            ('PH', '菲律宾', 'Philippines', '亚洲'),
            ('VN', '越南', 'Vietnam', '亚洲'),
            ('ID', '印度尼西亚', 'Indonesia', '亚洲'),
            ('IN', '印度', 'India', '亚洲'),
            ('RU', '俄罗斯', 'Russia', '欧洲'),
            ('SA', '沙特阿拉伯', 'Saudi Arabia', '亚洲'),
            ('AE', '阿联酋', 'United Arab Emirates', '亚洲'),
            ('TR', '土耳其', 'Turkey', '亚洲'),
            ('EG', '埃及', 'Egypt', '非洲'),
            ('ZA', '南非', 'South Africa', '非洲'),
            ('BR', '巴西', 'Brazil', '南美洲'),
            ('MX', '墨西哥', 'Mexico', '北美洲'),
            ('CL', '智利', 'Chile', '南美洲'),
            ('AR', '阿根廷', 'Argentina', '南美洲'),
            ('PE', '秘鲁', 'Peru', '南美洲'),
            ('CO', '哥伦比亚', 'Colombia', '南美洲')
        ]
        
        for code, name, name_en, continent in countries:
            country = Country(
                code=code,
                name=name,
                name_en=name_en,
                continent=continent,
                is_active=True
            )
            db.session.add(country)
        
        print(f'{len(countries)} 个国家数据已创建')
        db.session.commit()
    
    if VisaType.query.count() == 0:
        country_map = {c.code: c for c in Country.query.all()}
        
        visa_types_data = [
            ('JP', 'TOURIST', '旅游签证', 'Tourist Visa', 7, 90, 15, False, 200, 300),
            ('JP', 'BUSINESS', '商务签证', 'Business Visa', 7, 90, 30, True, 300, 400),
            ('JP', 'WORK', '工作签证', 'Work Visa', 14, 365, 365, True, 500, 800),
            ('KR', 'TOURIST', '旅游签证', 'Tourist Visa', 5, 90, 30, False, 150, 250),
            ('KR', 'BUSINESS', '商务签证', 'Business Visa', 5, 90, 30, True, 250, 350),
            ('US', 'B1B2', '旅游商务签证', 'Tourist/Business Visa', 10, 3650, 180, True, 160, 1200),
            ('US', 'STUDENT', '学生签证', 'Student Visa', 14, 365, 365, True, 160, 1500),
            ('GB', 'STANDARD', '标准旅游签证', 'Standard Visitor Visa', 15, 180, 180, False, 95, 800),
            ('GB', 'BUSINESS', '商务签证', 'Business Visa', 15, 180, 180, True, 95, 1000),
            ('DE', 'SCHENGEN', '申根签证', 'Schengen Visa', 10, 90, 90, False, 80, 600),
            ('FR', 'SCHENGEN', '申根签证', 'Schengen Visa', 10, 90, 90, False, 80, 600),
            ('IT', 'SCHENGEN', '申根签证', 'Schengen Visa', 10, 90, 90, False, 80, 600),
            ('ES', 'SCHENGEN', '申根签证', 'Schengen Visa', 10, 90, 90, False, 80, 600),
            ('AU', 'TOURIST', '旅游签证', 'Tourist Visa', 14, 365, 90, True, 140, 1000),
            ('CA', 'TOURIST', '旅游签证', 'Tourist Visa', 20, 365, 180, True, 100, 800),
            ('NZ', 'TOURIST', '旅游签证', 'Tourist Visa', 14, 180, 90, False, 165, 1000),
            ('SG', 'TOURIST', '旅游签证', 'Tourist Visa', 3, 30, 30, False, 150, 200),
            ('SG', 'BUSINESS', '商务签证', 'Business Visa', 3, 30, 30, True, 150, 300),
            ('MY', 'TOURIST', '旅游签证', 'Tourist Visa', 3, 30, 30, False, 80, 150),
            ('TH', 'TOURIST', '旅游签证', 'Tourist Visa', 3, 30, 30, False, 100, 150),
            ('PH', 'TOURIST', '旅游签证', 'Tourist Visa', 5, 30, 30, False, 150, 200),
            ('VN', 'TOURIST', '旅游签证', 'Tourist Visa', 3, 30, 30, False, 150, 200),
            ('ID', 'TOURIST', '旅游签证', 'Tourist Visa', 3, 30, 30, False, 150, 200),
            ('IN', 'TOURIST', '旅游签证', 'Tourist Visa', 7, 180, 90, True, 400, 500),
            ('RU', 'TOURIST', '旅游签证', 'Tourist Visa', 10, 30, 30, False, 300, 500),
            ('SA', 'TOURIST', '旅游签证', 'Tourist Visa', 7, 90, 30, True, 400, 600),
            ('AE', 'TOURIST', '旅游签证', 'Tourist Visa', 5, 30, 30, False, 300, 500),
            ('TR', 'TOURIST', '旅游签证', 'Tourist Visa', 5, 30, 30, False, 200, 300),
            ('EG', 'TOURIST', '旅游签证', 'Tourist Visa', 7, 30, 30, False, 150, 250),
            ('ZA', 'TOURIST', '旅游签证', 'Tourist Visa', 10, 90, 90, False, 200, 400),
            ('BR', 'TOURIST', '旅游签证', 'Tourist Visa', 15, 90, 90, False, 300, 500),
            ('MX', 'TOURIST', '旅游签证', 'Tourist Visa', 10, 180, 180, True, 400, 500),
            ('CL', 'TOURIST', '旅游签证', 'Tourist Visa', 10, 90, 90, False, 200, 400),
            ('AR', 'TOURIST', '旅游签证', 'Tourist Visa', 15, 90, 90, False, 250, 400),
            ('PE', 'TOURIST', '旅游签证', 'Tourist Visa', 10, 90, 90, False, 200, 400),
            ('CO', 'TOURIST', '旅游签证', 'Tourist Visa', 10, 90, 90, False, 200, 400)
        ]
        
        for country_code, code, name, name_en, days, validity, stay, multiple, fee, service_fee in visa_types_data:
            country = country_map.get(country_code)
            if country:
                visa_type = VisaType(
                    country_id=country.id,
                    code=code,
                    name=name,
                    name_en=name_en,
                    description=f'{country.name}{name}',
                    processing_days=days,
                    validity_days=validity,
                    stay_days=stay,
                    multiple_entry=multiple,
                    fee=fee,
                    service_fee=service_fee,
                    is_active=True
                )
                db.session.add(visa_type)
        
        print('签证类型数据已创建')
        db.session.commit()
    
    if MaterialChecklist.query.count() == 0:
        visa_types = VisaType.query.all()
        
        standard_materials = [
            ('护照', 'Passport', '身份证明', '有效期超过6个月的护照原件，至少有2页空白签证页', True, 1),
            ('照片', 'Photos', '身份证明', '近期6个月内拍摄的白底彩色照片，尺寸根据签证类型要求', True, 2),
            ('身份证', 'ID Card', '身份证明', '身份证正反面复印件', True, 3),
            ('户口本', 'Household Register', '身份证明', '户口本整本复印件（如有）', False, 4),
            ('在职证明', 'Employment Letter', '工作证明', '公司抬头纸打印的在职证明，需包含职位、薪资、入职时间、准假证明等', True, 5),
            ('营业执照', 'Business License', '工作证明', '公司营业执照副本复印件加盖公章', True, 6),
            ('银行流水', 'Bank Statement', '资产证明', '近3-6个月银行流水单，需显示稳定收入', True, 7),
            ('存款证明', 'Certificate of Deposit', '资产证明', '银行开具的存款证明（如有要求）', False, 8),
            ('行程单', 'Itinerary', '行程安排', '详细的行程安排，包括机票预订单、酒店预订单等', True, 9),
            ('保险单', 'Insurance', '行程安排', '境外旅行医疗保险单，保额需符合要求', True, 10),
            ('申请表', 'Application Form', '其他', '完整填写并签名的签证申请表', True, 11),
            ('邀请信', 'Invitation Letter', '其他', '商务/探亲访友签证所需的邀请信', False, 12),
            ('结婚证', 'Marriage Certificate', '其他', '已婚人士需提供结婚证复印件', False, 13),
            ('房产证', 'Property Certificate', '资产证明', '房产证复印件（如有）', False, 14),
            ('车辆行驶证', 'Vehicle License', '资产证明', '车辆行驶证复印件（如有）', False, 15)
        ]
        
        for visa_type in visa_types:
            for name, name_en, category, requirements, required, sort_order in standard_materials:
                material = MaterialChecklist(
                    visa_type_id=visa_type.id,
                    name=name,
                    name_en=name_en,
                    category=category,
                    requirements=requirements,
                    is_required=required,
                    sort_order=sort_order,
                    is_active=True
                )
                db.session.add(material)
        
        print('材料清单数据已创建')
        db.session.commit()
    
    print('\n数据库初始化完成！')
    print('\n请使用以下账户登录:')
    print('  管理员: admin / admin123')
    print('  经理: manager / manager123')
    print('  员工: staff / staff123')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
