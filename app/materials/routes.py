from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.materials import materials
from app.materials.forms import CountryForm, VisaTypeForm, ChecklistForm
from app.models import Country, VisaType, MaterialChecklist
from app import db

@materials.route('/')
@login_required
def index():
    if not current_user.is_manager():
        flash('只有经理或管理员可以访问此页面', 'warning')
        return redirect(url_for('main.index'))
    
    countries = Country.query.order_by(Country.name).all()
    visa_types = VisaType.query.order_by(VisaType.country_id, VisaType.name).all()
    checklists = MaterialChecklist.query.order_by(MaterialChecklist.visa_type_id, MaterialChecklist.sort_order).all()
    
    return render_template('materials/index.html',
                         countries=countries,
                         visa_types=visa_types,
                         checklists=checklists)

@materials.route('/countries')
@login_required
def countries():
    if not current_user.is_manager():
        flash('只有经理或管理员可以访问此页面', 'warning')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = Country.query.order_by(Country.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('materials/countries.html',
                         pagination=pagination,
                         countries=pagination.items)

@materials.route('/countries/add', methods=['GET', 'POST'])
@login_required
def add_country():
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    form = CountryForm()
    if form.validate_on_submit():
        existing = Country.query.filter_by(code=form.code.data.upper()).first()
        if existing:
            flash('国家代码已存在', 'danger')
            return redirect(url_for('materials.edit_country', id=existing.id))
        
        country = Country(
            code=form.code.data.upper(),
            name=form.name.data,
            name_en=form.name_en.data,
            continent=form.continent.data,
            is_active=form.is_active.data
        )
        db.session.add(country)
        db.session.commit()
        flash(f'国家 {country.name} 添加成功！', 'success')
        return redirect(url_for('materials.countries'))
    
    return render_template('materials/country_form.html', form=form, title='添加国家')

@materials.route('/countries/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_country(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    country = Country.query.get_or_404(id)
    form = CountryForm(obj=country)
    
    if form.validate_on_submit():
        if form.code.data.upper() != country.code:
            existing = Country.query.filter_by(code=form.code.data.upper()).first()
            if existing and existing.id != country.id:
                flash('国家代码已存在', 'danger')
                return redirect(url_for('materials.edit_country', id=country.id))
        
        country.code = form.code.data.upper()
        country.name = form.name.data
        country.name_en = form.name_en.data
        country.continent = form.continent.data
        country.is_active = form.is_active.data
        
        db.session.commit()
        flash(f'国家 {country.name} 已更新', 'success')
        return redirect(url_for('materials.countries'))
    
    return render_template('materials/country_form.html', form=form, title='编辑国家', country=country)

@materials.route('/countries/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_country(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    country = Country.query.get_or_404(id)
    country.is_active = not country.is_active
    db.session.commit()
    status = '启用' if country.is_active else '禁用'
    flash(f'国家 {country.name} 已{status}', 'success')
    return redirect(url_for('materials.countries'))

@materials.route('/visa-types')
@login_required
def visa_types():
    if not current_user.is_manager():
        flash('只有经理或管理员可以访问此页面', 'warning')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    country_id = request.args.get('country_id', type=int)
    
    query = VisaType.query.join(Country)
    if country_id:
        query = query.filter_by(country_id=country_id)
    
    pagination = query.order_by(Country.name, VisaType.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    countries = Country.query.order_by(Country.name).all()
    
    return render_template('materials/visa_types.html',
                         pagination=pagination,
                         visa_types=pagination.items,
                         countries=countries,
                         selected_country=country_id)

@materials.route('/visa-types/add', methods=['GET', 'POST'])
@login_required
def add_visa_type():
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    form = VisaTypeForm()
    form.country_id.choices = [(0, '请选择国家')] + [
        (c.id, c.name) for c in Country.query.filter_by(is_active=True).order_by(Country.name).all()
    ]
    
    if form.validate_on_submit():
        visa_type = VisaType(
            country_id=form.country_id.data,
            code=form.code.data.upper(),
            name=form.name.data,
            name_en=form.name_en.data,
            description=form.description.data,
            processing_days=form.processing_days.data,
            validity_days=form.validity_days.data,
            stay_days=form.stay_days.data,
            multiple_entry=form.multiple_entry.data,
            fee=form.fee.data or 0,
            service_fee=form.service_fee.data or 0,
            is_active=form.is_active.data
        )
        db.session.add(visa_type)
        db.session.commit()
        flash(f'签证类型 {visa_type.name} 添加成功！', 'success')
        return redirect(url_for('materials.visa_types'))
    
    return render_template('materials/visa_type_form.html', form=form, title='添加签证类型')

@materials.route('/visa-types/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_visa_type(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    visa_type = VisaType.query.get_or_404(id)
    form = VisaTypeForm(obj=visa_type)
    form.country_id.choices = [(0, '请选择国家')] + [
        (c.id, c.name) for c in Country.query.order_by(Country.name).all()
    ]
    
    if form.validate_on_submit():
        visa_type.country_id = form.country_id.data
        visa_type.code = form.code.data.upper()
        visa_type.name = form.name.data
        visa_type.name_en = form.name_en.data
        visa_type.description = form.description.data
        visa_type.processing_days = form.processing_days.data
        visa_type.validity_days = form.validity_days.data
        visa_type.stay_days = form.stay_days.data
        visa_type.multiple_entry = form.multiple_entry.data
        visa_type.fee = form.fee.data or 0
        visa_type.service_fee = form.service_fee.data or 0
        visa_type.is_active = form.is_active.data
        
        db.session.commit()
        flash(f'签证类型 {visa_type.name} 已更新', 'success')
        return redirect(url_for('materials.visa_types'))
    
    return render_template('materials/visa_type_form.html', 
                         form=form, 
                         title='编辑签证类型', 
                         visa_type=visa_type)

@materials.route('/visa-types/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_visa_type(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    visa_type = VisaType.query.get_or_404(id)
    visa_type.is_active = not visa_type.is_active
    db.session.commit()
    status = '启用' if visa_type.is_active else '禁用'
    flash(f'签证类型 {visa_type.name} 已{status}', 'success')
    return redirect(url_for('materials.visa_types'))

@materials.route('/checklists')
@login_required
def checklists():
    if not current_user.is_manager():
        flash('只有经理或管理员可以访问此页面', 'warning')
        return redirect(url_for('main.index'))
    
    visa_type_id = request.args.get('visa_type_id', type=int)
    
    query = MaterialChecklist.query
    if visa_type_id:
        query = query.filter_by(visa_type_id=visa_type_id)
    
    checklists = query.order_by(MaterialChecklist.sort_order, MaterialChecklist.name).all()
    
    visa_types = VisaType.query.join(Country).order_by(Country.name, VisaType.name).all()
    
    return render_template('materials/checklists.html',
                         checklists=checklists,
                         visa_types=visa_types,
                         selected_visa_type=visa_type_id)

@materials.route('/checklists/add', methods=['GET', 'POST'])
@login_required
def add_checklist():
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    form = ChecklistForm()
    form.visa_type_id.choices = [(0, '请选择签证类型')] + [
        (vt.id, f'{vt.country.name} - {vt.name}') 
        for vt in VisaType.query.filter_by(is_active=True).join(Country).all()
    ]
    
    if form.validate_on_submit():
        checklist = MaterialChecklist(
            visa_type_id=form.visa_type_id.data,
            name=form.name.data,
            name_en=form.name_en.data,
            description=form.description.data,
            requirements=form.requirements.data,
            category=form.category.data,
            sort_order=form.sort_order.data or 0,
            is_required=form.is_required.data,
            is_active=form.is_active.data
        )
        db.session.add(checklist)
        db.session.commit()
        flash(f'材料 {checklist.name} 添加成功！', 'success')
        return redirect(url_for('materials.checklists', visa_type_id=form.visa_type_id.data))
    
    return render_template('materials/checklist_form.html', form=form, title='添加材料')

@materials.route('/checklists/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_checklist(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    checklist = MaterialChecklist.query.get_or_404(id)
    form = ChecklistForm(obj=checklist)
    form.visa_type_id.choices = [(0, '请选择签证类型')] + [
        (vt.id, f'{vt.country.name} - {vt.name}') 
        for vt in VisaType.query.join(Country).all()
    ]
    
    if form.validate_on_submit():
        checklist.visa_type_id = form.visa_type_id.data
        checklist.name = form.name.data
        checklist.name_en = form.name_en.data
        checklist.description = form.description.data
        checklist.requirements = form.requirements.data
        checklist.category = form.category.data
        checklist.sort_order = form.sort_order.data or 0
        checklist.is_required = form.is_required.data
        checklist.is_active = form.is_active.data
        
        db.session.commit()
        flash(f'材料 {checklist.name} 已更新', 'success')
        return redirect(url_for('materials.checklists', visa_type_id=form.visa_type_id.data))
    
    return render_template('materials/checklist_form.html', 
                         form=form, 
                         title='编辑材料', 
                         checklist=checklist)

@materials.route('/checklists/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_checklist(id):
    if not current_user.is_manager():
        flash('只有经理或管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    checklist = MaterialChecklist.query.get_or_404(id)
    checklist.is_active = not checklist.is_active
    db.session.commit()
    status = '启用' if checklist.is_active else '禁用'
    flash(f'材料 {checklist.name} 已{status}', 'success')
    return redirect(url_for('materials.checklists', visa_type_id=checklist.visa_type_id))
