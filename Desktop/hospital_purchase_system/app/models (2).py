from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class Company(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.Text, default="")
    phone = db.Column(db.String(100), default="")
    tax_id = db.Column(db.String(50), default="")
    bank_account = db.Column(db.String(100), default="")
    account_name = db.Column(db.String(255), default="")
    bank_name = db.Column(db.String(255), default="")
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class Unit(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class Item(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, default="")
    default_price = db.Column(db.Numeric(12, 2), default=0)
    unit_id = db.Column(db.Integer, db.ForeignKey('unit.id'))
    unit = db.relationship('Unit')
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class PurchaseOrder(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    po_number = db.Column(db.String(100), unique=True, nullable=False)
    order_date = db.Column(db.Date, nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    company = db.relationship('Company')
    department = db.Column(db.String(255), default='โรงพยาบาลสิงห์บุรี')
    department_address = db.Column(db.Text, default='๙๕๗/๓ ตำบลบางพุทรา อำเภอเมืองสิงห์บุรี จังหวัดสิงห์บุรี ๑๖๐๐๐')
    department_phone = db.Column(db.String(100), default='036-522507')
    delivery_days = db.Column(db.Integer, default=30)
    delivery_date_text = db.Column(db.String(255), default='')
    delivery_place = db.Column(db.String(255), default='โรงพยาบาลสิงห์บุรี ๙๕๗/๓')
    warranty_text = db.Column(db.String(255), default='-')
    project_number = db.Column(db.String(100), default='')
    contract_control_number = db.Column(db.String(100), default='')
    buyer_name = db.Column(db.String(255), default='')
    buyer_position = db.Column(db.String(255), default='หัวหน้าเจ้าหน้าที่')
    note_1 = db.Column(db.Text, default='การจัดการแสตมป์ให้เป็นไปตามประมวลกฎหมายรัษฎากร หากต้องการให้ใบสั่งซื้อมีผลตามกฎหมาย')
    note_2 = db.Column(db.Text, default='ใบสั่งซื้อนี้อ้างอิงตามเลขที่โครงการและรายการที่ระบุไว้ โดยวิธีเฉพาะเจาะจง')
    vat_rate = db.Column(db.Numeric(5, 2), default=7)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    lines = db.relationship('OrderLine', cascade='all, delete-orphan', backref='order', order_by='OrderLine.id')

    @property
    def subtotal(self):
        return sum((line.total for line in self.lines), 0)

    @property
    def vat_amount(self):
        return round(float(self.subtotal) * float(self.vat_rate) / 100, 2)

    @property
    def grand_total(self):
        return round(float(self.subtotal) + float(self.vat_amount), 2)

class OrderLine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('purchase_order.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'))
    item = db.relationship('Item')
    description = db.Column(db.String(500), nullable=False)
    quantity = db.Column(db.Numeric(12, 2), nullable=False, default=1)
    unit_name = db.Column(db.String(100), nullable=False)
    unit_price = db.Column(db.Numeric(12, 2), nullable=False, default=0)

    @property
    def total(self):
        return round(float(self.quantity) * float(self.unit_price), 2)

class ProcurementDetail(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('purchase_order.id'), unique=True, nullable=False)
    order = db.relationship('PurchaseOrder', backref=db.backref('procurement', uselist=False, cascade='all, delete-orphan'))
    document_no = db.Column(db.String(120), default='สห ๐๐๓๓.๒๐๕.๑๒/')
    buddhist_month_year = db.Column(db.String(120), default='กรกฎาคม ๒๕๖๙')
    subject_summary = db.Column(db.String(500), default='เวชภัณฑ์มิใช่ยา')
    purpose = db.Column(db.Text, default='ใช้ในการรักษาผู้ป่วย')
    budget_source = db.Column(db.Text, default='เงินนอกงบประมาณจาก เงินบำรุงโรงพยาบาลสิงห์บุรี')
    fiscal_year = db.Column(db.String(20), default='๒๕๖๙')
    procurement_method = db.Column(db.String(120), default='วิธีเฉพาะเจาะจง')
    allocation_amount = db.Column(db.Numeric(14,2), default=0)
    spent_before = db.Column(db.Numeric(14,2), default=0)
    officer_name = db.Column(db.String(255), default='นางพิณนภา ศริพันธุ์')
    head_officer_name = db.Column(db.String(255), default='นายชัชวาลย์ บุญญฤทธิ์')
    director_name = db.Column(db.String(255), default='นายพิรุณ ปิตะหงษ์นันท์')
    inspector_1 = db.Column(db.String(255), default='นางสาวกัญญพัชร ธนกิจการค้า')
    inspector_1_position = db.Column(db.String(255), default='เภสัชกร')
    inspector_2 = db.Column(db.String(255), default='นางสาวชุลีพร สุขมี')
    inspector_2_position = db.Column(db.String(255), default='เจ้าพนักงานเภสัชกรรมชำนาญงาน')
    inspector_3 = db.Column(db.String(255), default='นางสาวกัญญาพัชร เลิศอนันตกูล')
    inspector_3_position = db.Column(db.String(255), default='เจ้าพนักงานเภสัชกรรม')
    specification_officer = db.Column(db.String(255), default='นางพิณนภา ศริพันธุ์')
    specification_position = db.Column(db.String(255), default='เภสัชกรชำนาญการ')
    specification_text = db.Column(db.Text, default='คุณลักษณะต้องเป็นของใหม่ ไม่เคยผ่านการใช้งาน มีคุณภาพตามมาตรฐานของผู้ผลิต และส่งมอบตรงตามรายการที่กำหนด')
