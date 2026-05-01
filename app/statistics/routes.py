from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import func, and_, or_
from flask import render_template, request
from flask_login import login_required
from app.statistics import statistics
from app.models import VisaApplication, Customer, Country, VisaType, User
from app import db

@statistics.route('/')
@login_required
def index():
    today = datetime.utcnow().date()
    start_of_month = datetime(today.year, today.month, 1).date()
    
    total_applications = VisaApplication.query.count()
    total_customers = Customer.query.count()
    
    current_month_applications = VisaApplication.query.filter(
        VisaApplication.created_at >= start_of_month
    ).count()
    
    status_counts = db.session.query(
        VisaApplication.status,
        func.count(VisaApplication.id).label('count')
    ).group_by(VisaApplication.status).all()
    
    status_stats = {}
    for status, count in status_counts:
        status_stats[status] = count
    
    approved_count = status_stats.get('approved', 0)
    rejected_count = status_stats.get('rejected', 0)
    total_decided = approved_count + rejected_count
    approval_rate = (approved_count / total_decided * 100) if total_decided > 0 else 0
    
    total_fee = db.session.query(
        func.sum(VisaApplication.total_fee)
    ).filter(VisaApplication.fee_paid == True).scalar() or Decimal(0)
    
    monthly_fee = db.session.query(
        func.sum(VisaApplication.total_fee)
    ).filter(
        VisaApplication.fee_paid == True,
        VisaApplication.created_at >= start_of_month
    ).scalar() or Decimal(0)
    
    return render_template('statistics/index.html',
                         total_applications=total_applications,
                         total_customers=total_customers,
                         current_month_applications=current_month_applications,
                         status_stats=status_stats,
                         approval_rate=round(approval_rate, 1),
                         total_fee=total_fee,
                         monthly_fee=monthly_fee)

@statistics.route('/by-country')
@login_required
def by_country():
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    query = db.session.query(
        Country.name.label('country_name'),
        Country.code.label('country_code'),
        VisaType.name.label('visa_type_name'),
        func.count(VisaApplication.id).label('count'),
        func.sum(VisaApplication.total_fee).label('total_fee')
    ).select_from(VisaApplication).join(
        VisaType, VisaApplication.visa_type_id == VisaType.id
    ).join(
        Country, VisaType.country_id == Country.id
    )
    
    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(VisaApplication.created_at >= start)
        except ValueError:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(VisaApplication.created_at < end)
        except ValueError:
            pass
    
    results = query.group_by(
        Country.name, Country.code, VisaType.name
    ).order_by(
        func.count(VisaApplication.id).desc()
    ).all()
    
    country_summary = {}
    for row in results:
        if row.country_name not in country_summary:
            country_summary[row.country_name] = {
                'code': row.country_code,
                'total_count': 0,
                'total_fee': Decimal(0),
                'visa_types': []
            }
        country_summary[row.country_name]['total_count'] += row.count or 0
        country_summary[row.country_name]['total_fee'] += row.total_fee or Decimal(0)
        country_summary[row.country_name]['visa_types'].append({
            'name': row.visa_type_name,
            'count': row.count,
            'fee': row.total_fee
        })
    
    return render_template('statistics/by_country.html',
                         country_summary=country_summary,
                         start_date=start_date,
                         end_date=end_date)

@statistics.route('/by-status')
@login_required
def by_status():
    statuses = ['draft', 'pending_submission', 'submitted', 'embassy_received', 
                'reviewing', 'approved', 'rejected', 'delivered', 'completed', 'cancelled']
    
    results = []
    for status in statuses:
        count = VisaApplication.query.filter_by(status=status).count()
        results.append({
            'status': status,
            'count': count
        })
    
    return render_template('statistics/by_status.html', results=results)

@statistics.route('/by-user')
@login_required
def by_user():
    results = db.session.query(
        User.username,
        User.role,
        func.count(VisaApplication.id).label('count')
    ).outerjoin(
        VisaApplication, User.id == VisaApplication.created_by
    ).group_by(
        User.id, User.username, User.role
    ).order_by(
        func.count(VisaApplication.id).desc()
    ).all()
    
    return render_template('statistics/by_user.html', results=results)

@statistics.route('/by-month')
@login_required
def by_month():
    months = 12
    today = datetime.utcnow()
    
    monthly_data = []
    for i in range(months):
        year = today.year
        month = today.month - i
        if month <= 0:
            month += 12
            year -= 1
        
        start_of_month = datetime(year, month, 1)
        if month == 12:
            end_of_month = datetime(year + 1, 1, 1)
        else:
            end_of_month = datetime(year, month + 1, 1)
        
        count = VisaApplication.query.filter(
            VisaApplication.created_at >= start_of_month,
            VisaApplication.created_at < end_of_month
        ).count()
        
        total_fee = db.session.query(
            func.sum(VisaApplication.total_fee)
        ).filter(
            VisaApplication.created_at >= start_of_month,
            VisaApplication.created_at < end_of_month,
            VisaApplication.fee_paid == True
        ).scalar() or Decimal(0)
        
        monthly_data.append({
            'year': year,
            'month': month,
            'label': f'{year}年{month}月',
            'count': count,
            'total_fee': total_fee
        })
    
    monthly_data.reverse()
    
    return render_template('statistics/by_month.html', monthly_data=monthly_data)

@statistics.route('/export')
@login_required
def export():
    return render_template('statistics/export.html')
