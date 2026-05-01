from flask_wtf import FlaskForm
from wtforms import (StringField, SelectField, TextAreaField, BooleanField, 
                     SubmitField, IntegerField, DecimalField)
from wtforms.validators import DataRequired, Length, Optional, NumberRange

class CountryForm(FlaskForm):
    code = StringField('国家代码', validators=[DataRequired(), Length(1, 10)])
    name = StringField('国家名称（中文）', validators=[DataRequired(), Length(1, 100)])
    name_en = StringField('国家名称（英文）', validators=[Optional(), Length(1, 100)])
    continent = SelectField('所属大洲', choices=[
        ('', '请选择'),
        ('亚洲', '亚洲'),
        ('欧洲', '欧洲'),
        ('北美洲', '北美洲'),
        ('南美洲', '南美洲'),
        ('非洲', '非洲'),
        ('大洋洲', '大洋洲')
    ], validators=[Optional()])
    is_active = BooleanField('启用', default=True)
    submit = SubmitField('保存')

class VisaTypeForm(FlaskForm):
    country_id = SelectField('所属国家', coerce=int, validators=[DataRequired()])
    code = StringField('签证类型代码', validators=[DataRequired(), Length(1, 20)])
    name = StringField('签证类型名称（中文）', validators=[DataRequired(), Length(1, 100)])
    name_en = StringField('签证类型名称（英文）', validators=[Optional(), Length(1, 100)])
    description = TextAreaField('描述', validators=[Optional()])
    
    processing_days = IntegerField('办理工作日', validators=[Optional(), NumberRange(min=1)])
    validity_days = IntegerField('有效期（天）', validators=[Optional(), NumberRange(min=1)])
    stay_days = IntegerField('最多停留天数', validators=[Optional(), NumberRange(min=1)])
    multiple_entry = BooleanField('多次入境')
    
    fee = DecimalField('签证费', validators=[Optional(), NumberRange(min=0)], places=2)
    service_fee = DecimalField('服务费', validators=[Optional(), NumberRange(min=0)], places=2)
    
    is_active = BooleanField('启用', default=True)
    submit = SubmitField('保存')

class ChecklistForm(FlaskForm):
    visa_type_id = SelectField('所属签证类型', coerce=int, validators=[DataRequired()])
    name = StringField('材料名称（中文）', validators=[DataRequired(), Length(1, 200)])
    name_en = StringField('材料名称（英文）', validators=[Optional(), Length(1, 200)])
    description = TextAreaField('描述', validators=[Optional()])
    requirements = TextAreaField('材料要求', validators=[Optional()])
    
    category = SelectField('材料类别', choices=[
        ('', '请选择'),
        ('身份证明', '身份证明'),
        ('资产证明', '资产证明'),
        ('工作证明', '工作证明'),
        ('行程安排', '行程安排'),
        ('其他', '其他')
    ], validators=[Optional()])
    sort_order = IntegerField('排序', validators=[Optional(), NumberRange(min=0)], default=0)
    is_required = BooleanField('必需材料', default=True)
    is_active = BooleanField('启用', default=True)
    submit = SubmitField('保存')
