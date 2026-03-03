from datetime import date
from . import db


class Client(db.Model):
    """Cliente: entidad que recibe facturas de ingreso."""

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    cif = db.Column(db.String(30), nullable=False, unique=True)
    direccion = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    facturas = db.relationship(
        "Invoice",
        back_populates="cliente",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )


class Provider(db.Model):
    """Proveedor: entidad emisora de facturas de gasto."""

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    cif = db.Column(db.String(30), nullable=False, unique=True)
    direccion = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    facturas = db.relationship(
        "Invoice",
        back_populates="proveedor",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )


class Invoice(db.Model):
    """Factura relacionada a un cliente (ingreso) o proveedor (gasto)."""

    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False, default=date.today)
    concepto = db.Column(db.String(255), nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    iva = db.Column(db.Float, nullable=False, default=0.0)
    retencion = db.Column(db.Float, nullable=False, default=0.0)
    total = db.Column(db.Float, nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # ingreso | gasto

    cliente_id = db.Column(db.Integer, db.ForeignKey("client.id"), nullable=True)
    proveedor_id = db.Column(db.Integer, db.ForeignKey("provider.id"), nullable=True)

    cliente = db.relationship("Client", back_populates="facturas")
    proveedor = db.relationship("Provider", back_populates="facturas")

    def calculate_total(self) -> float:
        """Cálculo de negocio: subtotal + IVA - retención."""
        return round((self.subtotal or 0) + (self.iva or 0) - (self.retencion or 0), 2)

    def assign_party(self, party_id: int | None):
        """Asigna cliente/proveedor en función del tipo de factura."""
        if self.tipo == "ingreso":
            self.cliente_id = party_id
            self.proveedor_id = None
        else:
            self.proveedor_id = party_id
            self.cliente_id = None

    @property
    def trimestre(self) -> int:
        return ((self.fecha.month - 1) // 3) + 1
