from flask import Flask, render_template, session, request

app = Flask(__name__)
app.secret_key = "hola123"


def obtener_contactos():
    return session.get("contactos", {})


def render_inicio(msj=""):
    return render_template("index.html", contactos=obtener_contactos(), msj=msj)


def contacto_ya_registrado(contactos, nombre, email, telefono):
    nombre = nombre.lower()
    email = email.lower()

    for contacto in contactos.values():
        nombre_existente = contacto.get("nombre", "").lower()
        email_existente = contacto.get("email", "").lower()
        telefono_existente = contacto.get("telefono", "")

        # Se considera duplicado si coincide correo o teléfono,
        # o si coinciden todos los datos principales.
        if email_existente == email or telefono_existente == telefono:
            return True
        if nombre_existente == nombre and email_existente == email:
            return True

    return False

@app.route("/")
def inicio():
    return render_inicio()

@app.route("/add_contactos", methods=["POST"])
def add_contactos():
    nombre = (request.form.get("nombre") or "").strip()
    email = (request.form.get("email") or "").strip()
    telefono = (request.form.get("telefono") or "").strip()

    contactos = obtener_contactos()

    if not (nombre and email and telefono):
        return render_inicio("Completa todos los campos.")

    if contacto_ya_registrado(contactos, nombre, email, telefono):
        return render_inicio("El contacto ya esta registrado.")

    ultimo_id = max([int(k) for k in contactos.keys()], default=0)
    identificador = str(ultimo_id + 1)
    contactos[identificador] = {
        "nombre": nombre,
        "email": email,
        "telefono": telefono,
    }
    session["contactos"] = contactos

    return render_inicio("Contacto agregado correctamente.")


@app.route("/ver_contactos")
def ver_contactos():
    contactos = obtener_contactos()
    if not contactos:
        return render_inicio("Aun no hay contactos registrados.")
    return render_inicio("Listado actualizado.")


@app.route("/del_contacto/<int:id>")
def del_contactos(id):
    contactos = obtener_contactos()

    eliminado = contactos.pop(str(id), None)
    session["contactos"] = contactos

    if eliminado:
        return render_inicio(f"Contacto eliminado: {eliminado.get('nombre', '')}")
    return render_inicio("Contacto inexistente.")


if __name__ == "__main__":
    app.run(debug=True)