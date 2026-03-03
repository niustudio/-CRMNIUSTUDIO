# CRM Administración (Flask + SQLite)

Sistema completo de contabilidad y administración con:
- Dashboard / noticias
- CRUD de clientes y proveedores
- Facturas de ingreso/gasto con cálculo automático
- Filtros por año/mes/trimestre/tipo
- Reportes de ingresos, gastos, IVA y retenciones

## Estructura

```text
crm-administracion/
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── models.py
│   ├── forms.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── clientes.html
│   │   ├── proveedores.html
│   │   ├── facturas.html
│   │   └── reportes.html
│   └── static/
│       ├── css/
│       └── js/
├── migrations/
├── venv/
├── requirements.txt
└── run.py
```

## Ejecución local desde cero

1. Crear entorno virtual (opcional recomendado):

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Inicializar migraciones y base de datos:

```bash
export FLASK_APP=run.py
flask db init
flask db migrate -m "init"
flask db upgrade
```

> En este repositorio ya existe carpeta `migrations/`; si ya inicializaste antes, salta `flask db init`.

4. Ejecutar aplicación:

```bash
python run.py
```

5. Abrir en navegador:

- http://127.0.0.1:5000

## Notas
- La base SQLite queda en `instance/crm.sqlite`.
- La descarga PDF se deja preparada como botón placeholder para implementar en una fase posterior.
