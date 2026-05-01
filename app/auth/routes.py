from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import auth
from app.auth.forms import LoginForm, RegistrationForm, ChangePasswordForm, EditProfileForm
from app.models import User
from app import db

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('用户名或密码错误', 'danger')
            return redirect(url_for('auth.login'))
        if not user.is_active:
            flash('您的账户已被禁用，请联系管理员', 'warning')
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            next_page = url_for('main.index')
        flash('登录成功！', 'success')
        return redirect(next_page)
    
    return render_template('auth/login.html', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('您已成功注销', 'info')
    return redirect(url_for('auth.login'))

@auth.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    if not current_user.is_admin():
        flash('只有管理员可以创建新用户', 'warning')
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'用户 {user.username} 创建成功！', 'success')
        return redirect(url_for('auth.users'))
    
    return render_template('auth/register.html', form=form)

@auth.route('/users')
@login_required
def users():
    if not current_user.is_admin():
        flash('只有管理员可以查看用户列表', 'warning')
        return redirect(url_for('main.index'))
    
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('auth/users.html', users=users)

@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = EditProfileForm(obj=current_user)
    if form.validate_on_submit():
        if form.email.data != current_user.email:
            existing = User.query.filter_by(email=form.email.data).first()
            if existing and existing.id != current_user.id:
                flash('该邮箱已被使用', 'danger')
                return redirect(url_for('auth.profile'))
        
        current_user.email = form.email.data
        db.session.commit()
        flash('个人信息已更新', 'success')
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/profile.html', form=form)

@auth.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.old_password.data):
            flash('旧密码错误', 'danger')
            return redirect(url_for('auth.change_password'))
        
        current_user.set_password(form.password.data)
        db.session.commit()
        flash('密码修改成功', 'success')
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/change_password.html', form=form)

@auth.route('/user/<int:id>/toggle-active')
@login_required
def toggle_user_active(id):
    if not current_user.is_admin():
        flash('只有管理员可以执行此操作', 'warning')
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('不能禁用自己的账户', 'danger')
        return redirect(url_for('auth.users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    status = '启用' if user.is_active else '禁用'
    flash(f'用户 {user.username} 已{status}', 'success')
    return redirect(url_for('auth.users'))

@auth.route('/user/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(id):
    if not current_user.is_admin():
        flash('只有管理员可以编辑用户', 'warning')
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(id)
    form = RegistrationForm(obj=user)
    
    if form.validate_on_submit():
        if form.username.data != user.username:
            existing = User.query.filter_by(username=form.username.data).first()
            if existing and existing.id != user.id:
                flash('该用户名已被使用', 'danger')
                return redirect(url_for('auth.edit_user', id=user.id))
        
        if form.email.data != user.email:
            existing = User.query.filter_by(email=form.email.data).first()
            if existing and existing.id != user.id:
                flash('该邮箱已被使用', 'danger')
                return redirect(url_for('auth.edit_user', id=user.id))
        
        user.username = form.username.data
        user.email = form.email.data
        user.role = form.role.data
        
        if form.password.data:
            user.set_password(form.password.data)
        
        db.session.commit()
        flash(f'用户 {user.username} 已更新', 'success')
        return redirect(url_for('auth.users'))
    
    return render_template('auth/edit_user.html', form=form, user=user)
