from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.customers import customers
from app.customers.forms import CustomerForm
from app.models import Customer, VisaApplication
from app import db

@customers.route('/')
@login_required
def list():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    search = request.args.get('search', '')
    
    query = Customer.query
    if search:
        query = query.filter(
            db.or_(
                Customer.name.contains(search),
                Customer.name_en.contains(search),
                Customer.passport_number.contains(search),
                Customer.phone.contains(search)
            )
        )
    
    pagination = query.order_by(Customer.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('customers/list.html', 
                         pagination=pagination, 
                         customers=pagination.items,
                         search=search)

@customers.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    form = CustomerForm()
    if form.validate_on_submit():
        existing = Customer.query.filter_by(passport_number=form.passport_number.data).first()
        if existing:
            flash('该护照号码已存在', 'danger')
            return redirect(url_for('customers.detail', id=existing.id))
        
        customer = Customer(
            name=form.name.data,
            name_en=form.name_en.data,
            gender=form.gender.data,
            birth_date=form.birth_date.data,
            birth_place=form.birth_place.data,
            nationality=form.nationality.data or '中国',
            passport_number=form.passport_number.data,
            passport_issue_date=form.passport_issue_date.data,
            passport_expiry_date=form.passport_expiry_date.data,
            passport_issue_place=form.passport_issue_place.data,
            id_card_number=form.id_card_number.data,
            phone=form.phone.data,
            email=form.email.data,
            address=form.address.data,
            emergency_contact=form.emergency_contact.data,
            emergency_phone=form.emergency_phone.data,
            occupation=form.occupation.data,
            company=form.company.data,
            company_address=form.company_address.data,
            education=form.education.data,
            marital_status=form.marital_status.data,
            notes=form.notes.data
        )
        db.session.add(customer)
        db.session.commit()
        flash(f'客户 {customer.name} 添加成功！', 'success')
        return redirect(url_for('customers.detail', id=customer.id))
    
    return render_template('customers/form.html', form=form, title='添加客户')

@customers.route('/<int:id>')
@login_required
def detail(id):
    customer = Customer.query.get_or_404(id)
    applications = VisaApplication.query.filter_by(customer_id=customer.id).order_by(
        VisaApplication.created_at.desc()
    ).all()
    
    return render_template('customers/detail.html', 
                         customer=customer, 
                         applications=applications)

@customers.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    customer = Customer.query.get_or_404(id)
    form = CustomerForm(obj=customer)
    
    if form.validate_on_submit():
        if form.passport_number.data != customer.passport_number:
            existing = Customer.query.filter_by(passport_number=form.passport_number.data).first()
            if existing and existing.id != customer.id:
                flash('该护照号码已存在', 'danger')
                return redirect(url_for('customers.edit', id=customer.id))
        
        form.populate_obj(customer)
        db.session.commit()
        flash(f'客户 {customer.name} 信息已更新', 'success')
        return redirect(url_for('customers.detail', id=customer.id))
    
    return render_template('customers/form.html', form=form, title='编辑客户', customer=customer)

@customers.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以删除客户', 'warning')
        return redirect(url_for('customers.list'))
    
    customer = Customer.query.get_or_404(id)
    
    if customer.applications.count() > 0:
        flash('该客户有关联的签证申请，无法删除', 'danger')
        return redirect(url_for('customers.detail', id=customer.id))
    
    name = customer.name
    db.session.delete(customer)
    db.session.commit()
    flash(f'客户 {name} 已删除', 'success')
    return redirect(url_for('customers.list'))

@customers.route('/search')
@login_required
def search():
    q = request.args.get('q', '')
    if q:
        customers = Customer.query.filter(
            db.or_(
                Customer.name.contains(q),
                Customer.name_en.contains(q),
                Customer.passport_number.contains(q),
                Customer.phone.contains(q)
            )
        ).limit(50).all()
    else:
        customers = []
    
    return render_template('customers/search_results.html', customers=customers, query=q)
