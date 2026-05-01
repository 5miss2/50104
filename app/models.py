from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='staff')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_manager(self):
        return self.role in ['admin', 'manager']
    
    def __repr__(self):
        return f'<User {self.username}>'

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    name_en = db.Column(db.String(100))
    gender = db.Column(db.String(10))
    birth_date = db.Column(db.Date)
    birth_place = db.Column(db.String(200))
    nationality = db.Column(db.String(50), default='中国')
    
    passport_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    passport_issue_date = db.Column(db.Date)
    passport_expiry_date = db.Column(db.Date)
    passport_issue_place = db.Column(db.String(100))
    
    id_card_number = db.Column(db.String(50), index=True)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column(db.String(500))
    emergency_contact = db.Column(db.String(100))
    emergency_phone = db.Column(db.String(20))
    
    occupation = db.Column(db.String(100))
    company = db.Column(db.String(200))
    company_address = db.Column(db.String(500))
    education = db.Column(db.String(50))
    marital_status = db.Column(db.String(20))
    
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    applications = db.relationship('VisaApplication', backref='customer', lazy='dynamic')
    
    def __repr__(self):
        return f'<Customer {self.name}>'

class Country(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    name_en = db.Column(db.String(100))
    continent = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    
    visa_types = db.relationship('VisaType', backref='country', lazy='dynamic')
    
    def __repr__(self):
        return f'<Country {self.name}>'

class VisaType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    country_id = db.Column(db.Integer, db.ForeignKey('country.id'), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    name_en = db.Column(db.String(100))
    description = db.Column(db.Text)
    
    processing_days = db.Column(db.Integer)
    validity_days = db.Column(db.Integer)
    stay_days = db.Column(db.Integer)
    multiple_entry = db.Column(db.Boolean, default=False)
    
    fee = db.Column(db.Numeric(10, 2), default=0)
    service_fee = db.Column(db.Numeric(10, 2), default=0)
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    applications = db.relationship('VisaApplication', backref='visa_type', lazy='dynamic')
    material_checklists = db.relationship('MaterialChecklist', backref='visa_type', lazy='dynamic')
    
    def __repr__(self):
        return f'<VisaType {self.name}>'

class MaterialChecklist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visa_type_id = db.Column(db.Integer, db.ForeignKey('visa_type.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    name_en = db.Column(db.String(200))
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    
    category = db.Column(db.String(50))
    sort_order = db.Column(db.Integer, default=0)
    is_required = db.Column(db.Boolean, default=True)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<MaterialChecklist {self.name}>'

class VisaApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    visa_type_id = db.Column(db.Integer, db.ForeignKey('visa_type.id'), nullable=False)
    
    status = db.Column(db.String(20), default='draft', index=True)
    
    purpose_of_visit = db.Column(db.String(200))
    intended_entry_date = db.Column(db.Date)
    intended_exit_date = db.Column(db.Date)
    intended_stay_days = db.Column(db.Integer)
    entry_port = db.Column(db.String(100))
    exit_port = db.Column(db.String(100))
    
    previous_visit = db.Column(db.Boolean, default=False)
    previous_visit_dates = db.Column(db.String(200))
    refused_before = db.Column(db.Boolean, default=False)
    refused_details = db.Column(db.Text)
    
    total_fee = db.Column(db.Numeric(10, 2), default=0)
    fee_paid = db.Column(db.Boolean, default=False)
    payment_date = db.Column(db.DateTime)
    payment_method = db.Column(db.String(50))
    
    submitted_at = db.Column(db.DateTime)
    embassy_received_at = db.Column(db.DateTime)
    reviewed_at = db.Column(db.DateTime)
    approved_at = db.Column(db.DateTime)
    rejected_at = db.Column(db.DateTime)
    issued_at = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)
    
    visa_number = db.Column(db.String(50))
    visa_validity_from = db.Column(db.Date)
    visa_validity_to = db.Column(db.Date)
    visa_stay_days = db.Column(db.Integer)
    visa_entry_type = db.Column(db.String(20))
    
    delivery_method = db.Column(db.String(50))
    tracking_number = db.Column(db.String(100))
    delivery_address = db.Column(db.String(500))
    delivery_contact = db.Column(db.String(100))
    delivery_phone = db.Column(db.String(20))
    
    rejection_reason = db.Column(db.Text)
    internal_notes = db.Column(db.Text)
    
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    materials = db.relationship('ApplicationMaterial', backref='application', lazy='dynamic', 
                                cascade='all, delete-orphan')
    status_history = db.relationship('ApplicationStatusHistory', backref='application', lazy='dynamic',
                                      cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='application', lazy='dynamic',
                                     cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.application_number:
            self.application_number = self._generate_application_number()
    
    def _generate_application_number(self):
        today = datetime.utcnow()
        prefix = f'VS{today.year}{today.month:02d}{today.day:02d}'
        last = VisaApplication.query.filter(
            VisaApplication.application_number.startswith(prefix)
        ).order_by(VisaApplication.application_number.desc()).first()
        if last:
            sequence = int(last.application_number[-4:]) + 1
        else:
            sequence = 1
        return f'{prefix}{sequence:04d}'
    
    def get_status_display(self):
        status_map = {
            'draft': '草稿',
            'pending_submission': '待提交',
            'submitted': '已提交',
            'embassy_received': '使馆已收',
            'reviewing': '审核中',
            'approved': '已出签',
            'rejected': '已拒签',
            'delivered': '已寄出',
            'completed': '已完成',
            'cancelled': '已取消'
        }
        return status_map.get(self.status, self.status)
    
    def get_status_badge_class(self):
        badge_map = {
            'draft': 'bg-secondary',
            'pending_submission': 'bg-info',
            'submitted': 'bg-primary',
            'embassy_received': 'bg-primary',
            'reviewing': 'bg-warning',
            'approved': 'bg-success',
            'rejected': 'bg-danger',
            'delivered': 'bg-info',
            'completed': 'bg-success',
            'cancelled': 'bg-secondary'
        }
        return badge_map.get(self.status, 'bg-secondary')
    
    def __repr__(self):
        return f'<VisaApplication {self.application_number}>'

class ApplicationMaterial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('visa_application.id'), nullable=False)
    checklist_id = db.Column(db.Integer, db.ForeignKey('material_checklist.id'))
    
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    file_path = db.Column(db.String(500))
    file_name = db.Column(db.String(200))
    file_size = db.Column(db.Integer)
    file_type = db.Column(db.String(50))
    
    is_provided = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    verified_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    verified_at = db.Column(db.DateTime)
    
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ApplicationMaterial {self.name}>'

class ApplicationStatusHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('visa_application.id'), nullable=False)
    
    status = db.Column(db.String(20), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    notes = db.Column(db.Text)
    
    def get_status_display(self):
        status_map = {
            'draft': '草稿',
            'pending_submission': '待提交',
            'submitted': '已提交',
            'embassy_received': '使馆已收',
            'reviewing': '审核中',
            'approved': '已出签',
            'rejected': '已拒签',
            'delivered': '已寄出',
            'completed': '已完成',
            'cancelled': '已取消'
        }
        return status_map.get(self.status, self.status)
    
    def __repr__(self):
        return f'<ApplicationStatusHistory {self.status}>'

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('visa_application.id'))
    
    type = db.Column(db.String(50), nullable=False)
    recipient = db.Column(db.String(200))
    recipient_type = db.Column(db.String(20), default='customer')
    
    subject = db.Column(db.String(200))
    content = db.Column(db.Text)
    
    sent_at = db.Column(db.DateTime)
    is_sent = db.Column(db.Boolean, default=False)
    send_error = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Notification {self.subject}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
