from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from .models import db, Company, Unit, Item, PurchaseOrder, OrderLine, ProcurementDetail
from .utils import money, baht_text, thai_digits

main_bp = Blueprint('main', __name__)

PROC_FIELDS = [
    'document_no','buddhist_month_year','subject_summary','purpose','budget_source','fiscal_year','procurement_method',
    'allocation_amount','spent_before','officer_name','head_officer_name','director_name',
    'inspector_1','inspector_1_position','inspector_2','inspector_2_position','inspector_3','inspector_3_position',
    'specification_officer','specification_position','specification_text'
]

def save_procurement(order):
    detail = order.procurement or ProcurementDetail(order=order)
    for field in PROC_FIELDS:
        value = request.form.get(field, '')
        if field in {'allocation_amount','spent_before'}:
            value = value or 0
        setattr(detail, field, value)
    if detail.id is None:
        db.session.add(detail)


@main_bp.app_template_filter('money')
def money_filter(v): return money(v)

@main_bp.app_template_filter('thai_digits')
def thai_digits_filter(v): return thai_digits(v)

@main_bp.app_template_filter('baht_text')
def baht_text_filter(v): return baht_text(v)

@main_bp.route('/')
def index():
    orders = PurchaseOrder.query.filter_by(is_active=True).order_by(PurchaseOrder.id.desc()).limit(20).all()
    return render_template('index.html', orders=orders)

@main_bp.route('/companies', methods=['GET','POST'])
def companies():
    if request.method == 'POST':
        c = Company(name=request.form['name'].strip(), address=request.form.get('address',''), phone=request.form.get('phone',''), tax_id=request.form.get('tax_id',''), bank_account=request.form.get('bank_account',''), account_name=request.form.get('account_name',''), bank_name=request.form.get('bank_name',''))
        db.session.add(c); db.session.commit(); flash('เพิ่มบริษัทแล้ว','success'); return redirect(url_for('main.companies'))
    return render_template('companies.html', rows=Company.query.order_by(Company.name).all())

@main_bp.post('/companies/<int:row_id>/toggle')
def company_toggle(row_id):
    row = Company.query.get_or_404(row_id); row.is_active = not row.is_active; db.session.commit(); return redirect(url_for('main.companies'))

@main_bp.route('/units', methods=['GET','POST'])
def units():
    if request.method == 'POST':
        db.session.add(Unit(name=request.form['name'].strip())); db.session.commit(); flash('เพิ่มหน่วยแล้ว','success'); return redirect(url_for('main.units'))
    return render_template('units.html', rows=Unit.query.order_by(Unit.name).all())

@main_bp.post('/units/<int:row_id>/toggle')
def unit_toggle(row_id):
    row=Unit.query.get_or_404(row_id); row.is_active=not row.is_active; db.session.commit(); return redirect(url_for('main.units'))

@main_bp.route('/items', methods=['GET','POST'])
def items():
    if request.method == 'POST':
        row=Item(name=request.form['name'].strip(), description=request.form.get('description',''), default_price=request.form.get('default_price') or 0, unit_id=request.form.get('unit_id') or None)
        db.session.add(row); db.session.commit(); flash('เพิ่มรายการแล้ว','success'); return redirect(url_for('main.items'))
    return render_template('items.html', rows=Item.query.order_by(Item.name).all(), units=Unit.query.filter_by(is_active=True).order_by(Unit.name).all())

@main_bp.post('/items/<int:row_id>/toggle')
def item_toggle(row_id):
    row=Item.query.get_or_404(row_id); row.is_active=not row.is_active; db.session.commit(); return redirect(url_for('main.items'))

@main_bp.route('/orders/new', methods=['GET','POST'])
def order_new():
    if request.method == 'POST':
        order = PurchaseOrder(
            po_number=request.form['po_number'].strip(),
            order_date=date.fromisoformat(request.form['order_date']),
            company_id=int(request.form['company_id']),
            department=request.form.get('department',''), department_address=request.form.get('department_address',''), department_phone=request.form.get('department_phone',''),
            delivery_days=int(request.form.get('delivery_days') or 30), delivery_date_text=request.form.get('delivery_date_text',''), delivery_place=request.form.get('delivery_place',''), warranty_text=request.form.get('warranty_text','-'),
            project_number=request.form.get('project_number',''), contract_control_number=request.form.get('contract_control_number',''), buyer_name=request.form.get('buyer_name',''), buyer_position=request.form.get('buyer_position','หัวหน้าเจ้าหน้าที่'),
            note_1=request.form.get('note_1',''), note_2=request.form.get('note_2',''), vat_rate=request.form.get('vat_rate') or 7
        )
        db.session.add(order)
        for i in range(1,7):
            desc=request.form.get(f'description_{i}','').strip()
            if not desc: continue
            order.lines.append(OrderLine(item_id=request.form.get(f'item_id_{i}') or None, description=desc, quantity=request.form.get(f'quantity_{i}') or 1, unit_name=request.form.get(f'unit_name_{i}',''), unit_price=request.form.get(f'unit_price_{i}') or 0))
        save_procurement(order)
        db.session.commit(); flash('บันทึกใบสั่งซื้อแล้ว','success'); return redirect(url_for('main.order_view', order_id=order.id))
    next_no=f"PO-{date.today().strftime('%Y%m')}-{PurchaseOrder.query.count()+1:04d}"
    return render_template('order_form.html', order=None, next_no=next_no, companies=Company.query.filter_by(is_active=True).order_by(Company.name).all(), items=Item.query.filter_by(is_active=True).order_by(Item.name).all(), today=date.today().isoformat())

@main_bp.route('/orders/<int:order_id>')
def order_view(order_id):
    return render_template('order_view.html', order=PurchaseOrder.query.get_or_404(order_id))

@main_bp.route('/orders/<int:order_id>/print')
def order_print(order_id):
    return render_template('order_print.html', order=PurchaseOrder.query.get_or_404(order_id))

@main_bp.route('/orders/<int:order_id>/edit', methods=['GET','POST'])
def order_edit(order_id):
    order=PurchaseOrder.query.get_or_404(order_id)
    if request.method=='POST':
        order.po_number=request.form['po_number'].strip(); order.order_date=date.fromisoformat(request.form['order_date']); order.company_id=int(request.form['company_id'])
        for f in ['department','department_address','department_phone','delivery_date_text','delivery_place','warranty_text','project_number','contract_control_number','buyer_name','buyer_position','note_1','note_2']:
            setattr(order,f,request.form.get(f,''))
        order.delivery_days=int(request.form.get('delivery_days') or 30); order.vat_rate=request.form.get('vat_rate') or 7
        order.lines.clear()
        for i in range(1,7):
            desc=request.form.get(f'description_{i}','').strip()
            if desc: order.lines.append(OrderLine(item_id=request.form.get(f'item_id_{i}') or None, description=desc, quantity=request.form.get(f'quantity_{i}') or 1, unit_name=request.form.get(f'unit_name_{i}',''), unit_price=request.form.get(f'unit_price_{i}') or 0))
        save_procurement(order)
        db.session.commit(); flash('แก้ไขแล้ว','success'); return redirect(url_for('main.order_view',order_id=order.id))
    return render_template('order_form.html', order=order, next_no=order.po_number, companies=Company.query.filter_by(is_active=True).order_by(Company.name).all(), items=Item.query.filter_by(is_active=True).order_by(Item.name).all(), today=order.order_date.isoformat())

@main_bp.route('/api/items/<int:item_id>')
def item_api(item_id):
    x=Item.query.get_or_404(item_id)
    return jsonify(name=x.name, description=x.description or x.name, price=float(x.default_price or 0), unit=x.unit.name if x.unit else '')
