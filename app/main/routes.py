from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.main import main
from app.models import VisaApplication, Customer, MaterialChecklist
from app import db

@main.route('/')
@login_required
def index():
    today = datetime.utcnow().date()
    applications = VisaApplication.query.order_by(VisaApplication.created_at.desc()).limit(10).all()
    total_applications = VisaApplication.query.count()
    pending_applications = VisaApplication.query.filter_by(status='pending').count()
    approved_applications = VisaApplication.query.filter_by(status='approved').count()
    rejected_applications = VisaApplication.query.filter_by(status='rejected').count()
    
    recent_customers = Customer.query.order_by(Customer.created_at.desc()).limit(5).all()
    
    return render_template('main/index.html', 
                         applications=applications,
                         total_applications=total_applications,
                         pending_applications=pending_applications,
                         approved_applications=approved_applications,
                         rejected_applications=rejected_applications,
                         recent_customers=recent_customers,
                         today=today)

@main.route('/dashboard')
@login_required
def dashboard():
    return redirect(url_for('main.index'))
