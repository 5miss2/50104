from decimal import Decimal
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import (StringField, DateField, SelectField, TextAreaField, 
                     DecimalField, BooleanField, SubmitField, HiddenField)
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from app.models import Country, VisaType

class ApplicationForm(FlaskForm):
    customer_id = HiddenField('客户ID')
    visa_type_id = SelectField('签证类型', coerce=int, validators=[DataRequired()])
    
    purpose_of_visit = StringField('访问目的', validators=[Optional(), Length(1, 200)])
    intended_entry_date = DateField('预计入境日期', validators=[Optional()])
    intended_exit_date = DateField('预计出境日期', validators=[Optional()])
    intended_stay_days = StringField('预计停留天数', validators=[Optional()])
    entry_port = StringField('入境口岸', validators=[Optional(), Length(1, 100)])
    exit_port = StringField('出境口岸', validators=[Optional(), Length(1, 100)])
    
    previous_visit = SelectField('是否有过该国访问记录', choices=[
        ('', '请选择'),
        ('1', '是'),
        ('0', '否')
    ], validators=[Optional()])
    previous_visit_dates = StringField('上次访问日期', validators=[Optional(), Length(1, 200)])
    refused_before = SelectField('是否曾被拒签', choices=[
        ('', '请选择'),
        ('1', '是'),
        ('0', '否')
    ], validators=[Optional()])
    refused_details = TextAreaField('拒签详情', validators=[Optional()])
    
    total_fee = DecimalField('总费用', validators=[Optional(), NumberRange(min=0)], places=2)
    fee_paid = SelectField('费用是否已付', choices=[
        ('', '请选择'),
        ('1', '是'),
        ('0', '否')
    ], validators=[Optional()])
    payment_method = SelectField('支付方式', choices=[
        ('', '请选择'),
        ('现金', '现金'),
        ('微信', '微信'),
        ('支付宝', '支付宝'),
        ('银行转账', '银行转账'),
        ('刷卡', '刷卡')
    ], validators=[Optional()])
    
    delivery_method = SelectField('护照回寄方式', choices=[
        ('', '请选择'),
        ('顺丰', '顺丰'),
        ('EMS', 'EMS'),
        ('自提', '自提'),
        ('其他', '其他')
    ], validators=[Optional()])
    tracking_number = StringField('快递单号', validators=[Optional(), Length(1, 100)])
    delivery_address = TextAreaField('寄送地址', validators=[Optional(), Length(1, 500)])
    delivery_contact = StringField('收件人', validators=[Optional(), Length(1, 100)])
    delivery_phone = StringField('联系电话', validators=[Optional(), Length(1, 20)])
    
    visa_number = StringField('签证号码', validators=[Optional(), Length(1, 50)])
    visa_validity_from = DateField('签证有效期从', validators=[Optional()])
    visa_validity_to = DateField('签证有效期至', validators=[Optional()])
    visa_stay_days = StringField('签证停留天数', validators=[Optional()])
    visa_entry_type = SelectField('签证入境类型', choices=[
        ('', '请选择'),
        ('单次', '单次'),
        ('两次', '两次'),
        ('多次', '多次')
    ], validators=[Optional()])
    
    rejection_reason = TextAreaField('拒签原因', validators=[Optional()])
    internal_notes = TextAreaField('内部备注', validators=[Optional()])
    
    submit = SubmitField('保存')

class StatusChangeForm(FlaskForm):
    status = SelectField('状态', validators=[DataRequired()])
    notes = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('确认更改')

class MaterialForm(FlaskForm):
    name = StringField('材料名称', validators=[DataRequired(), Length(1, 200)])
    description = TextAreaField('描述', validators=[Optional()])
    is_provided = SelectField('是否已提供', choices=[
        ('1', '是'),
        ('0', '否')
    ], validators=[Optional()])
    is_verified = SelectField('是否已核验', choices=[
        ('1', '是'),
        ('0', '否')
    ], validators=[Optional()])
    notes = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('保存')
