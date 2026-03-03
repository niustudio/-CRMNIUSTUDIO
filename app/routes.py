from collections import defaultdict
from datetime import date
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import extract, func
from . import db
from .forms import ClientForm, InvoiceFilterForm, InvoiceForm, ProviderForm
from .models import Client, Invoice, Provider

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    total_clientes = Client.query.count()
    total_proveedores = Provider.query.count()
    total_facturas = Invoice.query.count()

    ingresos = db.session.query(func.coalesce(func.sum(Invoice.total), 0.0)).filter_by(tipo="ingreso").scalar()
    gastos = db.session.query(func.coalesce(func.sum(Invoice.total), 0.0)).filter_by(tipo="gasto").scalar()

    ultimas_facturas = Invoice.query.order_by(Invoice.fecha.desc(), Invoice.id.desc()).limit(5).all()

    noticias = [
        "Recuerda presentar el IVA trimestral antes del día 20 del mes siguiente.",
        "Verifica que todas las facturas incluyan CIF y datos fiscales completos.",
        "Mantén conciliadas las facturas de proveedores para evitar descuadres.",
    ]

    return render_template(
        "dashboard.html",
        total_clientes=total_clientes,
        total_proveedores=total_proveedores,
        total_facturas=total_facturas,
        ingresos=ingresos,
        gastos=gastos,
        ultimas_facturas=ultimas_facturas,
        noticias=noticias,
    )


@main_bp.route("/clientes", methods=["GET", "POST"])
def clientes():
    form = ClientForm()
    if form.validate_on_submit():
        cliente = Client(
            nombre=form.nombre.data.strip(),
            cif=form.cif.data.strip(),
            direccion=form.direccion.data.strip(),
        )
        db.session.add(cliente)
        db.session.commit()
        flash("Cliente creado correctamente.", "success")
        return redirect(url_for("main.clientes"))

    clientes_list = Client.query.order_by(Client.nombre.asc()).all()
    return render_template("clientes.html", form=form, clientes=clientes_list)


@main_bp.route("/clientes/<int:cliente_id>")
def cliente_detalle(cliente_id):
    cliente = Client.query.get_or_404(cliente_id)
    facturas = cliente.facturas.order_by(Invoice.fecha.desc()).all()
    return render_template("cliente_detalle.html", cliente=cliente, facturas=facturas)


@main_bp.route("/clientes/<int:cliente_id>/editar", methods=["GET", "POST"])
def editar_cliente(cliente_id):
    cliente = Client.query.get_or_404(cliente_id)
    form = ClientForm(obj=cliente)
    if form.validate_on_submit():
        form.populate_obj(cliente)
        db.session.commit()
        flash("Cliente actualizado correctamente.", "success")
        return redirect(url_for("main.clientes"))
    return render_template("cliente_form.html", form=form, titulo="Editar cliente")


@main_bp.post("/clientes/<int:cliente_id>/eliminar")
def eliminar_cliente(cliente_id):
    cliente = Client.query.get_or_404(cliente_id)
    db.session.delete(cliente)
    db.session.commit()
    flash("Cliente eliminado.", "info")
    return redirect(url_for("main.clientes"))


@main_bp.route("/proveedores", methods=["GET", "POST"])
def proveedores():
    form = ProviderForm()
    if form.validate_on_submit():
        proveedor = Provider(
            nombre=form.nombre.data.strip(),
            cif=form.cif.data.strip(),
            direccion=form.direccion.data.strip(),
        )
        db.session.add(proveedor)
        db.session.commit()
        flash("Proveedor creado correctamente.", "success")
        return redirect(url_for("main.proveedores"))

    proveedores_list = Provider.query.order_by(Provider.nombre.asc()).all()
    return render_template("proveedores.html", form=form, proveedores=proveedores_list)


@main_bp.route("/proveedores/<int:proveedor_id>")
def proveedor_detalle(proveedor_id):
    proveedor = Provider.query.get_or_404(proveedor_id)
    facturas = proveedor.facturas.order_by(Invoice.fecha.desc()).all()
    return render_template("proveedor_detalle.html", proveedor=proveedor, facturas=facturas)


@main_bp.route("/proveedores/<int:proveedor_id>/editar", methods=["GET", "POST"])
def editar_proveedor(proveedor_id):
    proveedor = Provider.query.get_or_404(proveedor_id)
    form = ProviderForm(obj=proveedor)
    if form.validate_on_submit():
        form.populate_obj(proveedor)
        db.session.commit()
        flash("Proveedor actualizado correctamente.", "success")
        return redirect(url_for("main.proveedores"))
    return render_template("proveedor_form.html", form=form, titulo="Editar proveedor")


@main_bp.post("/proveedores/<int:proveedor_id>/eliminar")
def eliminar_proveedor(proveedor_id):
    proveedor = Provider.query.get_or_404(proveedor_id)
    db.session.delete(proveedor)
    db.session.commit()
    flash("Proveedor eliminado.", "info")
    return redirect(url_for("main.proveedores"))


def _set_party_choices(form: InvoiceForm):
    """Carga dinámicamente clientes o proveedores para el selector del formulario."""
    tipo = form.tipo.data or request.args.get("tipo", "ingreso")
    if tipo == "gasto":
        form.party_id.label.text = "Proveedor"
        form.party_id.choices = [(p.id, f"{p.nombre} ({p.cif})") for p in Provider.query.order_by(Provider.nombre).all()]
    else:
        form.party_id.label.text = "Cliente"
        form.party_id.choices = [(c.id, f"{c.nombre} ({c.cif})") for c in Client.query.order_by(Client.nombre).all()]


@main_bp.route("/facturas", methods=["GET", "POST"])
def facturas():
    form = InvoiceForm()
    _set_party_choices(form)

    if request.method == "POST":
        _set_party_choices(form)

    if form.validate_on_submit():
        if not form.party_id.data:
            flash("Debes seleccionar un cliente/proveedor.", "danger")
            return redirect(url_for("main.facturas", tipo=form.tipo.data))

        factura = Invoice(
            fecha=form.fecha.data,
            tipo=form.tipo.data,
            concepto=form.concepto.data.strip(),
            subtotal=form.subtotal.data,
            iva=form.iva.data,
            retencion=form.retencion.data,
            total=0,
        )
        factura.assign_party(form.party_id.data)
        factura.total = factura.calculate_total()

        db.session.add(factura)
        db.session.commit()
        flash("Factura creada correctamente.", "success")
        return redirect(url_for("main.facturas"))

    filter_form = InvoiceFilterForm(request.args)
    years = [row[0] for row in db.session.query(extract("year", Invoice.fecha).label("year")).distinct().order_by("year").all()]
    filter_form.year.choices = [(0, "Todos")] + [(int(y), str(int(y))) for y in years if y]
    filter_form.month.choices = [(0, "Todos")] + [(i, str(i)) for i in range(1, 13)]
    filter_form.quarter.choices = [(0, "Todos")] + [(i, f"T{i}") for i in range(1, 5)]

    query = Invoice.query
    if filter_form.year.data:
        query = query.filter(extract("year", Invoice.fecha) == filter_form.year.data)
    if filter_form.month.data:
        query = query.filter(extract("month", Invoice.fecha) == filter_form.month.data)
    if filter_form.quarter.data:
        month_start = (filter_form.quarter.data - 1) * 3 + 1
        query = query.filter(extract("month", Invoice.fecha).between(month_start, month_start + 2))
    if filter_form.tipo.data == 1:
        query = query.filter(Invoice.tipo == "ingreso")
    elif filter_form.tipo.data == 2:
        query = query.filter(Invoice.tipo == "gasto")

    facturas_list = query.order_by(Invoice.fecha.desc(), Invoice.id.desc()).all()
    return render_template("facturas.html", form=form, filter_form=filter_form, facturas=facturas_list)


@main_bp.route("/facturas/<int:factura_id>")
def factura_detalle(factura_id):
    factura = Invoice.query.get_or_404(factura_id)
    return render_template("factura_detalle.html", factura=factura)


@main_bp.route("/reportes")
def reportes():
    selected_year = request.args.get("year", type=int) or date.today().year

    yearly_invoices = Invoice.query.filter(extract("year", Invoice.fecha) == selected_year).all()
    by_quarter = defaultdict(lambda: {"ingresos": 0.0, "gastos": 0.0, "iva_rep": 0.0, "iva_sop": 0.0, "retenciones": 0.0})

    ingresos_total = 0.0
    gastos_total = 0.0
    iva_repercutido = 0.0
    iva_soportado = 0.0
    retenciones_total = 0.0

    for factura in yearly_invoices:
        q = factura.trimestre
        if factura.tipo == "ingreso":
            by_quarter[q]["ingresos"] += factura.total
            by_quarter[q]["iva_rep"] += factura.iva
            ingresos_total += factura.total
            iva_repercutido += factura.iva
        else:
            by_quarter[q]["gastos"] += factura.total
            by_quarter[q]["iva_sop"] += factura.iva
            gastos_total += factura.total
            iva_soportado += factura.iva
        by_quarter[q]["retenciones"] += factura.retencion
        retenciones_total += factura.retencion

    years = [row[0] for row in db.session.query(extract("year", Invoice.fecha)).distinct().order_by(extract("year", Invoice.fecha).desc()).all()]
    year_choices = [int(y) for y in years if y]
    if selected_year not in year_choices:
        year_choices = [selected_year] + year_choices

    return render_template(
        "reportes.html",
        selected_year=selected_year,
        year_choices=year_choices,
        by_quarter=by_quarter,
        ingresos_total=ingresos_total,
        gastos_total=gastos_total,
        iva_repercutido=iva_repercutido,
        iva_soportado=iva_soportado,
        retenciones_total=retenciones_total,
    )
