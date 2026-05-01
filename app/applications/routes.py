from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.applications import applications
from app.applications.forms import ApplicationForm, StatusChangeForm, MaterialForm
from app.models import (VisaApplication, Customer, VisaType, Country, 
                        ApplicationMaterial, ApplicationStatusHistory, User,
                        STATUS_DISPLAY_MAP, STATUS_FLOW, STATUS_CANCELLED)
from app import db

STATUS_CHOICES = [(status, label) for status, label in STATUS_DISPLAY_MAP.items()]

@applications.route('/')
@login_required
def list():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    
    query = VisaApplication.query
    
    if status:
        query = query.filter_by(status=status)
    
    if search:
        query = query.join(Customer).filter(
            db.or_(
                VisaApplication.application_number.contains(search),
                Customer.name.contains(search),
                Customer.passport_number.contains(search)
            )
        )
    
    pagination = query.order_by(VisaApplication.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('applications/list.html',
                         pagination=pagination,
                         applications=pagination.items,
                         status=status,
                         search=search,
                         status_choices=STATUS_CHOICES)

@applications.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    customer_id = request.args.get('customer_id', type=int)
    customer = None
    
    if customer_id:
        customer = Customer.query.get_or_404(customer_id)
    
    form = ApplicationForm()
    form.visa_type_id.choices = [
        (vt.id, f'{vt.country.name} - {vt.name}') 
        for vt in VisaType.query.filter_by(is_active=True).join(Country).all()
    ]
    
    if form.validate_on_submit():
        if customer_id:
            cid = customer_id
        else:
            cid = form.customer_id.data
            if not cid:
                flash('请选择客户', 'danger')
                return redirect(url_for('applications.add'))
        
        visa_type = VisaType.query.get(form.visa_type_id.data)
        
        application = VisaApplication(
            customer_id=cid,
            visa_type_id=form.visa_type_id.data,
            status='draft',
            purpose_of_visit=form.purpose_of_visit.data,
            intended_entry_date=form.intended_entry_date.data,
            intended_exit_date=form.intended_exit_date.data,
            intended_stay_days=form.intended_stay_days.data,
            entry_port=form.entry_port.data,
            exit_port=form.exit_port.data,
            previous_visit=form.previous_visit.data == '1' if form.previous_visit.data else False,
            previous_visit_dates=form.previous_visit_dates.data,
            refused_before=form.refused_before.data == '1' if form.refused_before.data else False,
            refused_details=form.refused_details.data,
            total_fee=form.total_fee.data or (visa_type.fee + visa_type.service_fee if visa_type else 0),
            fee_paid=form.fee_paid.data == '1' if form.fee_paid.data else False,
            payment_method=form.payment_method.data,
            delivery_method=form.delivery_method.data,
            delivery_address=form.delivery_address.data,
            delivery_contact=form.delivery_contact.data,
            delivery_phone=form.delivery_phone.data,
            internal_notes=form.internal_notes.data,
            created_by=current_user.id
        )
        
        db.session.add(application)
        
        history = ApplicationStatusHistory(
            application=application,
            status='draft',
            changed_by=current_user.id,
            notes='创建申请'
        )
        db.session.add(history)
        
        if visa_type:
            for checklist in visa_type.material_checklists.filter_by(is_active=True).all():
                material = ApplicationMaterial(
                    application=application,
                    checklist_id=checklist.id,
                    name=checklist.name,
                    description=checklist.description,
                    is_provided=False,
                    is_verified=False
                )
                db.session.add(material)
        
        db.session.commit()
        flash(f'签证申请 {application.application_number} 创建成功！', 'success')
        return redirect(url_for('applications.detail', id=application.id))
    
    return render_template('applications/form.html', 
                         form=form, 
                         title='新建签证申请',
                         customer=customer)

@applications.route('/<int:id>')
@login_required
def detail(id):
    application = VisaApplication.query.get_or_404(id)
    status_history = ApplicationStatusHistory.query.filter_by(
        application_id=application.id
    ).order_by(ApplicationStatusHistory.changed_at.desc()).all()
    
    materials = ApplicationMaterial.query.filter_by(
        application_id=application.id
    ).order_by(ApplicationMaterial.created_at).all()
    
    materials_status = application.check_materials_completeness()
    
    flow_steps = application.get_flow_steps_for_display()
    
    return render_template('applications/detail.html',
                         application=application,
                         status_history=status_history,
                         materials=materials,
                         materials_status=materials_status,
                         flow_steps=flow_steps)

@applications.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    application = VisaApplication.query.get_or_404(id)
    form = ApplicationForm(obj=application)
    form.visa_type_id.choices = [
        (vt.id, f'{vt.country.name} - {vt.name}') 
        for vt in VisaType.query.filter_by(is_active=True).join(Country).all()
    ]
    
    if form.validate_on_submit():
        application.visa_type_id = form.visa_type_id.data
        application.purpose_of_visit = form.purpose_of_visit.data
        application.intended_entry_date = form.intended_entry_date.data
        application.intended_exit_date = form.intended_exit_date.data
        application.intended_stay_days = form.intended_stay_days.data
        application.entry_port = form.entry_port.data
        application.exit_port = form.exit_port.data
        application.previous_visit = form.previous_visit.data == '1' if form.previous_visit.data else False
        application.previous_visit_dates = form.previous_visit_dates.data
        application.refused_before = form.refused_before.data == '1' if form.refused_before.data else False
        application.refused_details = form.refused_details.data
        application.total_fee = form.total_fee.data
        application.fee_paid = form.fee_paid.data == '1' if form.fee_paid.data else False
        application.payment_method = form.payment_method.data
        application.delivery_method = form.delivery_method.data
        application.tracking_number = form.tracking_number.data
        application.delivery_address = form.delivery_address.data
        application.delivery_contact = form.delivery_contact.data
        application.delivery_phone = form.delivery_phone.data
        application.visa_number = form.visa_number.data
        application.visa_validity_from = form.visa_validity_from.data
        application.visa_validity_to = form.visa_validity_to.data
        application.visa_stay_days = form.visa_stay_days.data
        application.visa_entry_type = form.visa_entry_type.data
        application.rejection_reason = form.rejection_reason.data
        application.internal_notes = form.internal_notes.data
        
        db.session.commit()
        flash(f'申请 {application.application_number} 已更新', 'success')
        return redirect(url_for('applications.detail', id=application.id))
    
    return render_template('applications/form.html', 
                         form=form, 
                         title='编辑签证申请',
                         application=application)

@applications.route('/<int:id>/status', methods=['GET', 'POST'])
@login_required
def change_status(id):
    application = VisaApplication.query.get_or_404(id)
    form = StatusChangeForm()
    
    available_statuses = application.get_available_next_statuses()
    form.status.choices = [(s, STATUS_DISPLAY_MAP.get(s, s)) for s in available_statuses]
    
    if form.validate_on_submit():
        old_status = application.status
        new_status = form.status.data
        
        if not application.can_transition_to(new_status):
            flash('无法从当前状态变更到该状态', 'danger')
            return redirect(url_for('applications.detail', id=application.id))
        
        if old_status != new_status:
            application.status = new_status
            now = datetime.utcnow()
            
            if new_status == 'submitted':
                application.submitted_at = now
            elif new_status == 'embassy_received':
                application.embassy_received_at = now
            elif new_status == 'approved':
                application.approved_at = now
            elif new_status == 'rejected':
                application.rejected_at = now
            elif new_status == 'delivered':
                application.delivered_at = now
            elif new_status == 'fee_paid':
                application.payment_date = now
                application.fee_paid = True
            
            history = ApplicationStatusHistory(
                application_id=application.id,
                status=new_status,
                changed_by=current_user.id,
                notes=form.notes.data
            )
            db.session.add(history)
            db.session.commit()
            
            flash(f'申请状态已更改为：{application.get_status_display()}', 'success')
        else:
            flash('状态未变更', 'info')
        
        return redirect(url_for('applications.detail', id=application.id))
    
    if available_statuses:
        form.status.data = available_statuses[0]
    
    return render_template('applications/change_status.html',
                         form=form,
                         application=application,
                         available_statuses=available_statuses)

@applications.route('/<int:app_id>/materials/add', methods=['GET', 'POST'])
@login_required
def add_material(app_id):
    application = VisaApplication.query.get_or_404(app_id)
    form = MaterialForm()
    
    if form.validate_on_submit():
        material = ApplicationMaterial(
            application_id=application.id,
            name=form.name.data,
            description=form.description.data,
            is_provided=form.is_provided.data == '1',
            is_verified=form.is_verified.data == '1',
            notes=form.notes.data
        )
        db.session.add(material)
        db.session.commit()
        flash('材料添加成功', 'success')
        return redirect(url_for('applications.detail', id=application.id))
    
    return render_template('applications/material_form.html',
                         form=form,
                         application=application,
                         title='添加材料')

@applications.route('/<int:app_id>/materials/<int:mat_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_material(app_id, mat_id):
    application = VisaApplication.query.get_or_404(app_id)
    material = ApplicationMaterial.query.get_or_404(mat_id)
    
    if material.application_id != application.id:
        abort(404)
    
    form = MaterialForm(obj=material)
    
    if form.validate_on_submit():
        material.name = form.name.data
        material.description = form.description.data
        material.is_provided = form.is_provided.data == '1'
        material.is_verified = form.is_verified.data == '1'
        if form.is_verified.data == '1' and not material.is_verified:
            material.verified_by = current_user.id
            material.verified_at = datetime.utcnow()
        material.notes = form.notes.data
        
        db.session.commit()
        flash('材料信息已更新', 'success')
        return redirect(url_for('applications.detail', id=application.id))
    
    form.is_provided.data = '1' if material.is_provided else '0'
    form.is_verified.data = '1' if material.is_verified else '0'
    
    return render_template('applications/material_form.html',
                         form=form,
                         application=application,
                         material=material,
                         title='编辑材料')

@applications.route('/<int:app_id>/materials/<int:mat_id>/delete', methods=['POST'])
@login_required
def delete_material(app_id, mat_id):
    application = VisaApplication.query.get_or_404(app_id)
    material = ApplicationMaterial.query.get_or_404(mat_id)
    
    if material.application_id != application.id:
        abort(404)
    
    name = material.name
    db.session.delete(material)
    db.session.commit()
    flash(f'材料 {name} 已删除', 'success')
    return redirect(url_for('applications.detail', id=application.id))
