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

STATUS_DRAFT = 'draft'
STATUS_MATERIALS_COLLECTING = 'materials_collecting'
STATUS_MATERIALS_VERIFYING = 'materials_verifying'
STATUS_MATERIALS_VERIFIED = 'materials_verified'
STATUS_FEE_PENDING = 'fee_pending'
STATUS_FEE_PAID = 'fee_paid'
STATUS_SUBMITTED = 'submitted'
STATUS_EMBASSY_RECEIVED = 'embassy_received'
STATUS_EMBASSY_PROCESSING = 'embassy_processing'
STATUS_APPROVED = 'approved'
STATUS_REJECTED = 'rejected'
STATUS_PASSPORT_RETURNED = 'passport_returned'
STATUS_NOTIFIED = 'notified'
STATUS_DELIVERING = 'delivering'
STATUS_DELIVERED = 'delivered'
STATUS_COMPLETED = 'completed'
STATUS_CANCELLED = 'cancelled'

STATUS_FLOW = [
    STATUS_DRAFT,
    STATUS_MATERIALS_COLLECTING,
    STATUS_MATERIALS_VERIFYING,
    STATUS_MATERIALS_VERIFIED,
    STATUS_FEE_PENDING,
    STATUS_FEE_PAID,
    STATUS_SUBMITTED,
    STATUS_EMBASSY_RECEIVED,
    STATUS_EMBASSY_PROCESSING,
    STATUS_APPROVED,
    STATUS_PASSPORT_RETURNED,
    STATUS_NOTIFIED,
    STATUS_DELIVERING,
    STATUS_DELIVERED,
    STATUS_COMPLETED
]

STATUS_DISPLAY_MAP = {
    STATUS_DRAFT: '草稿',
    STATUS_MATERIALS_COLLECTING: '材料收集中',
    STATUS_MATERIALS_VERIFYING: '材料审核中',
    STATUS_MATERIALS_VERIFIED: '材料已审核',
    STATUS_FEE_PENDING: '待缴费',
    STATUS_FEE_PAID: '已缴费',
    STATUS_SUBMITTED: '已递交使馆',
    STATUS_EMBASSY_RECEIVED: '使馆已签收',
    STATUS_EMBASSY_PROCESSING: '使馆处理中',
    STATUS_APPROVED: '已出签',
    STATUS_REJECTED: '已拒签',
    STATUS_PASSPORT_RETURNED: '护照已取回',
    STATUS_NOTIFIED: '已通知客户',
    STATUS_DELIVERING: '邮寄中',
    STATUS_DELIVERED: '已送达',
    STATUS_COMPLETED: '已完成',
    STATUS_CANCELLED: '已取消'
}

STATUS_BADGE_MAP = {
    STATUS_DRAFT: 'bg-secondary',
    STATUS_MATERIALS_COLLECTING: 'bg-info',
    STATUS_MATERIALS_VERIFYING: 'bg-warning',
    STATUS_MATERIALS_VERIFIED: 'bg-success',
    STATUS_FEE_PENDING: 'bg-warning',
    STATUS_FEE_PAID: 'bg-success',
    STATUS_SUBMITTED: 'bg-primary',
    STATUS_EMBASSY_RECEIVED: 'bg-primary',
    STATUS_EMBASSY_PROCESSING: 'bg-warning',
    STATUS_APPROVED: 'bg-success',
    STATUS_REJECTED: 'bg-danger',
    STATUS_PASSPORT_RETURNED: 'bg-info',
    STATUS_NOTIFIED: 'bg-info',
    STATUS_DELIVERING: 'bg-primary',
    STATUS_DELIVERED: 'bg-success',
    STATUS_COMPLETED: 'bg-success',
    STATUS_CANCELLED: 'bg-secondary'
}

STATUS_TRANSITIONS = {
    STATUS_DRAFT: [STATUS_MATERIALS_COLLECTING, STATUS_CANCELLED],
    STATUS_MATERIALS_COLLECTING: [STATUS_MATERIALS_VERIFYING, STATUS_CANCELLED, STATUS_DRAFT],
    STATUS_MATERIALS_VERIFYING: [STATUS_MATERIALS_VERIFIED, STATUS_MATERIALS_COLLECTING, STATUS_CANCELLED],
    STATUS_MATERIALS_VERIFIED: [STATUS_FEE_PENDING, STATUS_MATERIALS_VERIFYING, STATUS_CANCELLED],
    STATUS_FEE_PENDING: [STATUS_FEE_PAID, STATUS_MATERIALS_VERIFIED, STATUS_CANCELLED],
    STATUS_FEE_PAID: [STATUS_SUBMITTED, STATUS_FEE_PENDING, STATUS_CANCELLED],
    STATUS_SUBMITTED: [STATUS_EMBASSY_RECEIVED, STATUS_FEE_PAID, STATUS_CANCELLED],
    STATUS_EMBASSY_RECEIVED: [STATUS_EMBASSY_PROCESSING, STATUS_SUBMITTED, STATUS_CANCELLED],
    STATUS_EMBASSY_PROCESSING: [STATUS_APPROVED, STATUS_REJECTED, STATUS_EMBASSY_RECEIVED, STATUS_CANCELLED],
    STATUS_APPROVED: [STATUS_PASSPORT_RETURNED, STATUS_EMBASSY_PROCESSING],
    STATUS_REJECTED: [STATUS_PASSPORT_RETURNED, STATUS_EMBASSY_PROCESSING],
    STATUS_PASSPORT_RETURNED: [STATUS_NOTIFIED, STATUS_APPROVED, STATUS_REJECTED],
    STATUS_NOTIFIED: [STATUS_DELIVERING, STATUS_COMPLETED, STATUS_PASSPORT_RETURNED],
    STATUS_DELIVERING: [STATUS_DELIVERED, STATUS_NOTIFIED],
    STATUS_DELIVERED: [STATUS_COMPLETED, STATUS_DELIVERING],
    STATUS_COMPLETED: [],
    STATUS_CANCELLED: []
}

STATUS_STEP_ICONS = {
    STATUS_DRAFT: 'bi-file-earmark-plus',
    STATUS_MATERIALS_COLLECTING: 'bi-box-seam',
    STATUS_MATERIALS_VERIFYING: 'bi-search',
    STATUS_MATERIALS_VERIFIED: 'bi-check-circle',
    STATUS_FEE_PENDING: 'bi-cash-stack',
    STATUS_FEE_PAID: 'bi-credit-card-2-front',
    STATUS_SUBMITTED: 'bi-send',
    STATUS_EMBASSY_RECEIVED: 'bi-inbox',
    STATUS_EMBASSY_PROCESSING: 'bi-hourglass-split',
    STATUS_APPROVED: 'bi-award',
    STATUS_REJECTED: 'bi-x-circle',
    STATUS_PASSPORT_RETURNED: 'bi-box-arrow-in-down',
    STATUS_NOTIFIED: 'bi-bell',
    STATUS_DELIVERING: 'bi-truck',
    STATUS_DELIVERED: 'bi-check2-circle',
    STATUS_COMPLETED: 'bi-flag-checkered'
}

class VisaApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    visa_type_id = db.Column(db.Integer, db.ForeignKey('visa_type.id'), nullable=False)
    
    status = db.Column(db.String(30), default=STATUS_DRAFT, index=True)
    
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
        return STATUS_DISPLAY_MAP.get(self.status, self.status)
    
    def get_status_badge_class(self):
        return STATUS_BADGE_MAP.get(self.status, 'bg-secondary')
    
    def get_status_icon(self):
        return STATUS_STEP_ICONS.get(self.status, 'bi-circle')
    
    def get_available_next_statuses(self):
        return STATUS_TRANSITIONS.get(self.status, [])
    
    def can_transition_to(self, target_status):
        return target_status in self.get_available_next_statuses()
    
    def get_process_step(self):
        try:
            return STATUS_FLOW.index(self.status)
        except ValueError:
            return -1
    
    def get_progress_percentage(self):
        current_step = self.get_process_step()
        if current_step < 0:
            return 0
        total_steps = len(STATUS_FLOW) - 1
        return int((current_step / total_steps) * 100)
    
    def get_flow_steps_for_display(self):
        steps = []
        current_index = self.get_process_step()
        
        for i, status in enumerate(STATUS_FLOW):
            if status == STATUS_APPROVED or status == STATUS_REJECTED:
                continue
            
            step = {
                'status': status,
                'display': STATUS_DISPLAY_MAP.get(status, status),
                'icon': STATUS_STEP_ICONS.get(status, 'bi-circle'),
                'is_completed': i < current_index,
                'is_current': i == current_index,
                'is_pending': i > current_index
            }
            steps.append(step)
        
        decision_index = STATUS_FLOW.index(STATUS_EMBASSY_PROCESSING)
        if self.status == STATUS_APPROVED or self.status == STATUS_REJECTED:
            steps.append({
                'status': self.status,
                'display': STATUS_DISPLAY_MAP.get(self.status, self.status),
                'icon': STATUS_STEP_ICONS.get(self.status, 'bi-circle'),
                'is_completed': True,
                'is_current': False,
                'is_pending': False,
                'is_decision': True
            })
            
            post_decision_statuses = STATUS_FLOW[STATUS_FLOW.index(STATUS_PASSPORT_RETURNED):]
            for status in post_decision_statuses:
                is_current = self.status == status
                is_completed = False
                try:
                    post_index = post_decision_statuses.index(status)
                    if self.status in [STATUS_APPROVED, STATUS_REJECTED]:
                        is_completed = post_decision_statuses.index(self.status) > post_index if self.status in post_decision_statuses else False
                except ValueError:
                    pass
                
                steps.append({
                    'status': status,
                    'display': STATUS_DISPLAY_MAP.get(status, status),
                    'icon': STATUS_STEP_ICONS.get(status, 'bi-circle'),
                    'is_completed': is_completed and not is_current,
                    'is_current': is_current,
                    'is_pending': not is_completed and not is_current
                })
        
        return steps
    
    def get_required_fields_for_status(self, target_status):
        required_fields = {
            STATUS_MATERIALS_COLLECTING: ['purpose_of_visit'],
            STATUS_MATERIALS_VERIFYING: [],
            STATUS_MATERIALS_VERIFIED: [],
            STATUS_FEE_PENDING: ['total_fee'],
            STATUS_FEE_PAID: ['payment_method'],
            STATUS_SUBMITTED: [],
            STATUS_EMBASSY_RECEIVED: [],
            STATUS_EMBASSY_PROCESSING: [],
            STATUS_APPROVED: ['visa_number', 'visa_validity_from', 'visa_validity_to'],
            STATUS_REJECTED: ['rejection_reason'],
            STATUS_PASSPORT_RETURNED: [],
            STATUS_NOTIFIED: [],
            STATUS_DELIVERING: ['tracking_number', 'delivery_address', 'delivery_contact', 'delivery_phone'],
            STATUS_DELIVERED: [],
            STATUS_COMPLETED: [],
        }
        return required_fields.get(target_status, [])
    
    def check_materials_completeness(self):
        required_materials = self.materials.filter_by(is_required=True).all()
        total_required = len(required_materials)
        if total_required == 0:
            return True, 100
        
        provided = sum(1 for m in required_materials if m.is_provided)
        verified = sum(1 for m in required_materials if m.is_verified)
        
        provided_percent = int((provided / total_required) * 100)
        verified_percent = int((verified / total_required) * 100)
        
        is_complete = provided == total_required
        is_verified = verified == total_required
        
        return {
            'total_required': total_required,
            'provided': provided,
            'verified': verified,
            'provided_percent': provided_percent,
            'verified_percent': verified_percent,
            'is_complete': is_complete,
            'is_verified': is_verified
        }
    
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
    
    status = db.Column(db.String(30), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    notes = db.Column(db.Text)
    
    def get_status_display(self):
        return STATUS_DISPLAY_MAP.get(self.status, self.status)
    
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
