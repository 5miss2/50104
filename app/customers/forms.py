from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, Email

class CustomerForm(FlaskForm):
    name = StringField('姓名', validators=[DataRequired(), Length(1, 100)])
    name_en = StringField('英文姓名', validators=[Optional(), Length(1, 100)])
    gender = SelectField('性别', choices=[
        ('', '请选择'),
        ('男', '男'),
        ('女', '女')
    ], validators=[Optional()])
    
    birth_date = DateField('出生日期', validators=[Optional()])
    birth_place = StringField('出生地', validators=[Optional(), Length(1, 200)])
    nationality = StringField('国籍', validators=[Optional(), Length(1, 50)])
    
    passport_number = StringField('护照号码', validators=[DataRequired(), Length(1, 50)])
    passport_issue_date = DateField('护照签发日期', validators=[Optional()])
    passport_expiry_date = DateField('护照有效期至', validators=[Optional()])
    passport_issue_place = StringField('护照签发地', validators=[Optional(), Length(1, 100)])
    
    id_card_number = StringField('身份证号码', validators=[Optional(), Length(1, 50)])
    phone = StringField('联系电话', validators=[Optional(), Length(1, 20)])
    email = StringField('电子邮箱', validators=[Optional(), Email(), Length(1, 100)])
    address = TextAreaField('联系地址', validators=[Optional(), Length(1, 500)])
    
    emergency_contact = StringField('紧急联系人', validators=[Optional(), Length(1, 100)])
    emergency_phone = StringField('紧急联系电话', validators=[Optional(), Length(1, 20)])
    
    occupation = StringField('职业', validators=[Optional(), Length(1, 100)])
    company = StringField('工作单位', validators=[Optional(), Length(1, 200)])
    company_address = TextAreaField('单位地址', validators=[Optional(), Length(1, 500)])
    education = SelectField('学历', choices=[
        ('', '请选择'),
        ('小学', '小学'),
        ('初中', '初中'),
        ('高中', '高中'),
        ('大专', '大专'),
        ('本科', '本科'),
        ('硕士', '硕士'),
        ('博士', '博士')
    ], validators=[Optional()])
    marital_status = SelectField('婚姻状况', choices=[
        ('', '请选择'),
        ('未婚', '未婚'),
        ('已婚', '已婚'),
        ('离异', '离异'),
        ('丧偶', '丧偶')
    ], validators=[Optional()])
    
    notes = TextAreaField('备注', validators=[Optional()])
    
    submit = SubmitField('保存')
