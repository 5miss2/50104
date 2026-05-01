from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(1, 64)])
    password = PasswordField('密码', validators=[DataRequired()])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')

class RegistrationForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(1, 64)])
    email = StringField('邮箱', validators=[DataRequired(), Length(1, 120), Email()])
    password = PasswordField('密码', validators=[
        DataRequired(), 
        EqualTo('password2', message='两次密码必须一致')
    ])
    password2 = PasswordField('确认密码', validators=[DataRequired()])
    role = SelectField('角色', choices=[
        ('staff', '普通员工'), 
        ('manager', '经理'), 
        ('admin', '管理员')
    ], default='staff')
    submit = SubmitField('注册')
    
    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('用户名已被使用')
    
    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('邮箱已被注册')

class ChangePasswordForm(FlaskForm):
    old_password = PasswordField('旧密码', validators=[DataRequired()])
    password = PasswordField('新密码', validators=[
        DataRequired(),
        EqualTo('password2', message='两次密码必须一致')
    ])
    password2 = PasswordField('确认新密码', validators=[DataRequired()])
    submit = SubmitField('修改密码')

class EditProfileForm(FlaskForm):
    email = StringField('邮箱', validators=[DataRequired(), Length(1, 120), Email()])
    submit = SubmitField('保存修改')
