from datetime import date, datetime
from decimal import Decimal
from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from sqlalchemy import or_
from .models import Company, Item, Purchase, PurchaseLine, Unit, db
from .utils import baht_text, to_decimal

main_bp = Blueprint("main", __name__)


@main_bp.app_template_filter("money")
def money(value):
    return f"{to_decimal(value):,.2f}"


@main_bp.app_context_processor
def inject_helpers():
    return {"baht_text": baht_text}


@main_bp.route("/")
def dashboard():
    return render_template(
        "dashboard.html",
        company_count=Company.query.filter_by(active=True).count(),
        item_count=Item.query.filter_by(active=True).count(),
        unit_count=Unit.query.filter_by(active=True).count(),
        purchase_count=Purchase.query.filter_by(active=True).count(),
        recent=Purchase.query.order_by(Purchase.id.desc()).limit(5).all(),
    )


# Companies
@main_bp.route("/companies")
def companies():
    q = request.args.get("q", "").strip()
    query = Company.query
    if q:
        query = query.filter(or_(Company.name.ilike(f"%{q}%"), Company.tax_id.ilike(f"%{q}%"), Company.phone.ilike(f"%{q}%")))
    return render_template("companies/list.html", companies=query.order_by(Company.name).all(), q=q)


@main_bp.route("/companies/new", methods=["GET", "POST"])
@main_bp.route("/companies/<int:company_id>/edit", methods=["GET", "POST"])
def company_form(company_id=None):
    company = Company.query.get_or_404(company_id) if company_id else Company()
    if request.method == "POST":
        company.name = request.form.get("name", "").strip()
        if not company.name:
            flash("กรุณากรอกชื่อบริษัท", "danger")
            return render_template("companies/form.html", company=company)
        for field in ["address", "phone", "tax_id", "bank_name", "bank_branch", "account_no", "account_name"]:
            setattr(company, field, request.form.get(field, "").strip())
        if not company_id:
            db.session.add(company)
        db.session.commit()
        flash("บันทึกข้อมูลบริษัทแล้ว", "success")
        return redirect(url_for("main.companies"))
    return render_template("companies/form.html", company=company)


@main_bp.post("/companies/<int:company_id>/toggle")
def company_toggle(company_id):
    company = Company.query.get_or_404(company_id)
    company.active = not company.active
    db.session.commit()
    flash("เปลี่ยนสถานะบริษัทแล้ว", "success")
    return redirect(url_for("main.companies"))


# Units
@main_bp.route("/units")
def units():
    q = request.args.get("q", "").strip()
    query = Unit.query
    if q:
        query = query.filter(Unit.name.ilike(f"%{q}%"))
    return render_template("units/list.html", units=query.order_by(Unit.name).all(), q=q)


@main_bp.route("/units/new", methods=["GET", "POST"])
@main_bp.route("/units/<int:unit_id>/edit", methods=["GET", "POST"])
def unit_form(unit_id=None):
    unit = Unit.query.get_or_404(unit_id) if unit_id else Unit()
    if request.method == "POST":
        unit.name = request.form.get("name", "").strip()
        if not unit.name:
            flash("กรุณากรอกชื่อหน่วย", "danger")
            return render_template("units/form.html", unit=unit)
        duplicate = Unit.query.filter(Unit.name == unit.name, Unit.id != (unit.id or 0)).first()
        if duplicate:
            flash("มีหน่วยนี้อยู่แล้ว", "danger")
            return render_template("units/form.html", unit=unit)
        if not unit_id:
            db.session.add(unit)
        db.session.commit()
        flash("บันทึกข้อมูลหน่วยแล้ว", "success")
        return redirect(url_for("main.units"))
    return render_template("units/form.html", unit=unit)


@main_bp.post("/units/<int:unit_id>/toggle")
def unit_toggle(unit_id):
    unit = Unit.query.get_or_404(unit_id)
    unit.active = not unit.active
    db.session.commit()
    flash("เปลี่ยนสถานะหน่วยแล้ว", "success")
    return redirect(url_for("main.units"))


# Items
@main_bp.route("/items")
def items():
    q = request.args.get("q", "").strip()
    query = Item.query
    if q:
        query = query.filter(or_(Item.name.ilike(f"%{q}%"), Item.code.ilike(f"%{q}%")))
    return render_template("items/list.html", items=query.order_by(Item.name).all(), q=q)


@main_bp.route("/items/new", methods=["GET", "POST"])
@main_bp.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
def item_form(item_id=None):
    item = Item.query.get_or_404(item_id) if item_id else Item()
    units = Unit.query.filter_by(active=True).order_by(Unit.name).all()
    if request.method == "POST":
        item.code = request.form.get("code", "").strip()
        item.name = request.form.get("name", "").strip()
        item.specification = request.form.get("specification", "").strip()
        item.default_price = to_decimal(request.form.get("default_price"))
        item.unit_id = request.form.get("unit_id", type=int)
        if not item.name or not item.unit_id:
            flash("กรุณากรอกชื่อเวชภัณฑ์และหน่วย", "danger")
            return render_template("items/form.html", item=item, units=units)
        if not item_id:
            db.session.add(item)
        db.session.commit()
        flash("บันทึกข้อมูลเวชภัณฑ์แล้ว", "success")
        return redirect(url_for("main.items"))
    return render_template("items/form.html", item=item, units=units)


@main_bp.post("/items/<int:item_id>/toggle")
def item_toggle(item_id):
    item = Item.query.get_or_404(item_id)
    item.active = not item.active
    db.session.commit()
    flash("เปลี่ยนสถานะเวชภัณฑ์แล้ว", "success")
    return redirect(url_for("main.items"))


@main_bp.get("/api/items/<int:item_id>")
def item_api(item_id):
    item = Item.query.get_or_404(item_id)
    return jsonify({
        "id": item.id,
        "name": item.name,
        "price": f"{item.default_price:.2f}",
        "unit_id": item.unit_id,
        "unit_name": item.unit.name,
        "specification": item.specification or "",
    })


# Purchases
@main_bp.route("/purchases")
def purchases():
    q = request.args.get("q", "").strip()
    query = Purchase.query.join(Company)
    if q:
        query = query.filter(or_(Purchase.po_number.ilike(f"%{q}%"), Purchase.project_number.ilike(f"%{q}%"), Company.name.ilike(f"%{q}%")))
    return render_template("purchases/list.html", purchases=query.order_by(Purchase.document_date.desc(), Purchase.id.desc()).all(), q=q)


def purchase_context(purchase):
    return {
        "purchase": purchase,
        "companies": Company.query.filter_by(active=True).order_by(Company.name).all(),
        "items": Item.query.filter_by(active=True).order_by(Item.name).all(),
        "units": Unit.query.filter_by(active=True).order_by(Unit.name).all(),
        "today": date.today().isoformat(),
    }


@main_bp.route("/purchases/new", methods=["GET", "POST"])
@main_bp.route("/purchases/<int:purchase_id>/edit", methods=["GET", "POST"])
def purchase_form(purchase_id=None):
    purchase = Purchase.query.get_or_404(purchase_id) if purchase_id else Purchase(document_date=date.today())
    if request.method == "POST":
        po_number = request.form.get("po_number", "").strip()
        duplicate = Purchase.query.filter(Purchase.po_number == po_number, Purchase.id != (purchase.id or 0)).first()
        if not po_number or duplicate:
            flash("กรุณากรอกเลขที่ใบสั่งซื้อที่ไม่ซ้ำ", "danger")
            return render_template("purchases/form.html", **purchase_context(purchase))

        purchase.po_number = po_number
        purchase.document_date = datetime.strptime(request.form.get("document_date"), "%Y-%m-%d").date()
        purchase.company_id = request.form.get("company_id", type=int)
        purchase.project_number = request.form.get("project_number", "").strip()
        purchase.contract_control_number = request.form.get("contract_control_number", "").strip()
        purchase.delivery_days = request.form.get("delivery_days", type=int) or 30
        purchase.delivery_place = request.form.get("delivery_place", "").strip()
        purchase.budget_source = request.form.get("budget_source", "").strip()
        purchase.note = request.form.get("note", "").strip()

        lines = []
        for index in range(1, 7):
            item_id = request.form.get(f"item_id_{index}", type=int)
            if not item_id:
                continue
            item = Item.query.get(item_id)
            quantity = to_decimal(request.form.get(f"quantity_{index}"))
            unit_price = to_decimal(request.form.get(f"unit_price_{index}"))
            unit_id = request.form.get(f"unit_id_{index}", type=int) or item.unit_id
            if quantity <= 0:
                continue
            lines.append(PurchaseLine(
                line_no=len(lines) + 1,
                item_id=item.id,
                description=request.form.get(f"description_{index}", "").strip() or item.name,
                specification=request.form.get(f"specification_{index}", "").strip() or item.specification,
                quantity=quantity,
                unit_id=unit_id,
                unit_price=unit_price,
                amount=(quantity * unit_price).quantize(Decimal("0.01")),
            ))

        if not purchase.company_id or not lines:
            flash("กรุณาเลือกบริษัทและเพิ่มอย่างน้อย 1 รายการ", "danger")
            return render_template("purchases/form.html", **purchase_context(purchase))

        if not purchase_id:
            db.session.add(purchase)
        purchase.lines.clear()
        purchase.lines.extend(lines)
        db.session.commit()
        flash("บันทึกใบสั่งซื้อแล้ว", "success")
        return redirect(url_for("main.purchase_detail", purchase_id=purchase.id))

    return render_template("purchases/form.html", **purchase_context(purchase))


@main_bp.route("/purchases/<int:purchase_id>")
def purchase_detail(purchase_id):
    return render_template("purchases/detail.html", purchase=Purchase.query.get_or_404(purchase_id))


@main_bp.post("/purchases/<int:purchase_id>/toggle")
def purchase_toggle(purchase_id):
    purchase = Purchase.query.get_or_404(purchase_id)
    purchase.active = not purchase.active
    db.session.commit()
    flash("เปลี่ยนสถานะเอกสารแล้ว", "success")
    return redirect(url_for("main.purchases"))


@main_bp.route("/purchases/<int:purchase_id>/print/<form_type>")
def print_form(purchase_id, form_type):
    purchase = Purchase.query.get_or_404(purchase_id)
    if form_type == "po":
        template = "print/purchase_single.html" if len(purchase.lines) == 1 else "print/purchase_multiple.html"
    elif form_type == "spec":
        template = "print/spec.html"
    elif form_type == "all":
        template = "print/all.html"
    else:
        return "ไม่พบแบบฟอร์ม", 404
    return render_template(template, purchase=purchase)
