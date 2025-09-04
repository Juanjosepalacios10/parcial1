from __future__ import annotations

from datetime import datetime
import re
import uuid

from flask import Flask, render_template, request, redirect, url_for, flash
from forms import EventForm, RegistrationForm

# -----------------------------------------------------------------------------
# App setup
# -----------------------------------------------------------------------------

app = Flask(__name__)
# En producción reemplazar por variable de entorno
app.config["SECRET_KEY"] = "replace-this-in-production"

# -----------------------------------------------------------------------------
# Datos en memoria (simula una base de datos)
# -----------------------------------------------------------------------------

CATEGORIES = ["Tecnología", "Académico", "Cultural", "Deportivo", "Social"]

def _slugify(text: str) -> str:
    """Convierte un título en un slug url-friendly."""
    text = re.sub(r"[^a-zA-Z0-9\s-]", "", text, flags=re.S).strip().lower()
    text = re.sub(r"\s+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text or str(uuid.uuid4())

def _now_date():
    return datetime.now().strftime("%Y-%m-%d")

def _now_time():
    return datetime.now().strftime("%H:%M")

def _event(title, description, date, time, location, category, max_attendees=50, featured=False):
    return {
        "id": str(uuid.uuid4()),
        "slug": _slugify(title),
        "title": title,
        "description": description,
        "date": date,
        "time": time,
        "location": location,
        "category": category,
        "max_attendees": max_attendees,
        "featured": featured,
        "attendees": [],
        "created_at": datetime.now(),
    }

EVENTS: list[dict] = [
    _event(
        "Feria de Tecnología 2024",
        "Exposición de startups, charlas y demostraciones de IA.",
        _now_date(),
        _now_time(),
        "Auditorio Central",
        "Tecnología",
        80,
        featured=True,
    ),
    _event(
        "Torneo Interfacultades",
        "Competencia amistosa con varias disciplinas deportivas.",
        _now_date(),
        _now_time(),
        "Polideportivo",
        "Deportivo",
        40,
        featured=False,
    ),
]

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------

def get_event_by_slug(slug: str) -> dict | None:
    for e in EVENTS:
        if e["slug"] == slug:
            return e
    return None

# -----------------------------------------------------------------------------
# Rutas
# -----------------------------------------------------------------------------

@app.route("/")
def index():
    """Página principal con eventos próximos y destacados."""
    upcoming = sorted(EVENTS, key=lambda e: (e["date"], e["time"]))
    highlighted = [e for e in upcoming if e.get("featured")]
    return render_template(
        "index.html",
        events=upcoming,
        featured_events=highlighted,
        categories=CATEGORIES,
    )

@app.route("/events/new", methods=["GET", "POST"])
def create_event():
    """Crear un nuevo evento."""
    form = EventForm()
    form.category.choices = [(c, c) for c in CATEGORIES]

    if form.validate_on_submit():
        new_e = _event(
            form.title.data,
            form.description.data,
            form.date.data.strftime("%Y-%m-%d"),
            form.time.data.strftime("%H:%M"),
            form.location.data,
            form.category.data,
            form.max_attendees.data,
            form.featured.data,
        )
        # Asegurar unicidad del slug
        base_slug = new_e["slug"]
        i = 2
        while get_event_by_slug(new_e["slug"]):
            new_e["slug"] = f"{base_slug}-{i}"
            i += 1

        EVENTS.append(new_e)
        flash("Evento creado correctamente.", "success")
        return redirect(url_for("event_detail", slug=new_e["slug"]))

    return render_template("create_event.html", form=form, categories=CATEGORIES)

@app.route("/events/<slug>")
def event_detail(slug: str):
    """Detalle de un evento específico."""
    event = get_event_by_slug(slug)
    if not event:
        flash("Evento no encontrado.", "warning")
        return redirect(url_for("index"))
    return render_template("event_detail.html", event=event)

@app.route("/events/<slug>/register", methods=["GET", "POST"])
def register_event(slug: str):
    """Registro de asistentes para un evento."""
    event = get_event_by_slug(slug)
    if not event:
        flash("Evento no encontrado.", "warning")
        return redirect(url_for("index"))

    form = RegistrationForm()
    # No permitir registrarse si está lleno
    if len(event["attendees"]) >= event["max_attendees"]:
        flash("Este evento alcanzó el cupo máximo.", "danger")
        return redirect(url_for("event_detail", slug=slug))

    if form.validate_on_submit():
        attendee = {
            "id": str(uuid.uuid4()),
            "name": form.name.data,
            "email": form.email.data,
            "registered_at": datetime.now(),
        }
        # Evitar duplicados por email
        if any(a["email"].lower() == attendee["email"].lower() for a in event["attendees"]):
            flash("Este correo ya está registrado para el evento.", "warning")
            return redirect(url_for("event_detail", slug=slug))

        event["attendees"].append(attendee)
        flash("Registro exitoso.", "success")
        return redirect(url_for("event_detail", slug=slug))

    return render_template("register_event.html", form=form, event=event)

@app.route("/category/<name>")
def category_events(name: str):
    """Listado de eventos pertenecientes a una categoría."""
    filtered = [e for e in EVENTS if e["category"].lower() == name.lower()]
    filtered = sorted(filtered, key=lambda e: (e["date"], e["time"]))
    return render_template("category_events.html", category=name, events=filtered)

# Punto de entrada local
if __name__ == "__main__":
    app.run(debug=True)