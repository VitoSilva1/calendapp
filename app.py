# --- Endpoint y función para forzar el envío de recordatorios manualmente ---
from flask import Flask, render_template_string, request
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
import smtplib
import calendar


app = Flask(__name__)


@app.route('/forzar_recordatorio')
def forzar_recordatorio():
    '''
    Endpoint para pruebas: fuerza el envío de recordatorios de tareas del día siguiente.
    Útil para pruebas unitarias y verificación manual.
    Uso: acceder a http://localhost:5000/forzar_recordatorio
    '''
    enviar_recordatorios()
    return 'Recordatorios enviados (si había tareas para mañana).'


tareas = {}


@app.route('/', methods=['GET', 'POST'])
def index():
    mes = int(request.args.get('mes', 8))
    anno = int(request.args.get('anno', 2025))
    cal = calendar.HTMLCalendar().formatmonth(anno, mes)
    mensaje = ''
    if request.method == 'POST':
        dia = int(request.form['dia'])
        descripcion = request.form['descripcion']
        correo = request.form['correo']
        fecha = f"{dia:02d}/{mes:02d}/{anno}"
        if fecha not in tareas:
            tareas[fecha] = []
        tareas[fecha].append({'descripcion': descripcion, 'correo': correo})
        mensaje = f'Tarea agregada para el {fecha}: {descripcion} (correo: {correo})'
    return render_template_string(TEMPLATE, cal=cal, mes=mes, anno=anno, tareas=tareas, mensaje=mensaje)


# Configuración SMTP (ajusta tus datos)
smtp_server = "smtp.gmail.com"
smtp_port = 465
sender_email = "victorsilvaormeno2@gmail.com"
sender_password = "Vito5150."

# Función para enviar correo


def enviar_correo(destinatario, asunto, cuerpo):
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = destinatario
    message["Subject"] = asunto
    message.attach(MIMEText(cuerpo, "plain"))
    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, destinatario, message.as_string())
        print(f"Correo enviado a {destinatario}")
    except Exception as e:
        print(f"Error al enviar el correo a {destinatario}: {e}")

# Job diario para enviar recordatorios de tareas del día siguiente


def enviar_recordatorios():
    '''
    Busca tareas para el día siguiente y envía un correo de recordatorio a cada destinatario.
    Esta función es llamada automáticamente por el scheduler y puede ser llamada manualmente para pruebas.
    '''
    manana = (datetime.now() + timedelta(days=1)).strftime('%d/%m/%Y')
    if manana in tareas:
        for tarea in tareas[manana]:
            enviar_correo(
                tarea['correo'],
                'Recordatorio de tarea',
                f"Recordatorio: tienes la siguiente tarea para mañana ({manana}):\n{tarea['descripcion']}"
            )


# Programar el job diario
scheduler = BackgroundScheduler()
scheduler.add_job(enviar_recordatorios, 'interval',
                  days=1, next_run_time=datetime.now())
scheduler.start()


TEMPLATE = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Calendario y Tareas</title>
    <style>
        table {border-collapse: collapse; width: 60%; margin: 20px auto;}
        th, td {border: 1px solid #888; padding: 8px; text-align: center;}
        th {background: #eee;}
        .tareas {margin: 20px auto; width: 60%;}
        .mensaje {color: green; text-align: center;}
    </style>
</head>
<body>
    <h2 style="text-align:center;">Calendario {{ mes }}/{{ anno }}</h2>
    <div style="text-align:center;">
        <form method="get" style="display:inline-block;">
            Mes: <input type="number" name="mes" min="1" max="12" value="{{ mes }}">
            Año: <input type="number" name="anno" min="1900" max="2100" value="{{ anno }}">
            <button type="submit">Ver</button>
        </form>
    </div>
    <div>{{ cal|safe }}</div>
    <div class="tareas">
        <h3>Agregar tarea</h3>
        <form method="post">
            Día: <input type="number" name="dia" min="1" max="31" required>
            Descripción: <input type="text" name="descripcion" required>
            Correo: <input type="email" name="correo" required>
            <button type="submit">Agregar</button>
        </form>
    </div>
    {% if mensaje %}<div class="mensaje">{{ mensaje }}</div>{% endif %}
    <div class="tareas">
        <h3>Tareas por fecha</h3>
        {% for fecha, lista in tareas.items() %}
            <b>{{ fecha }}</b>:
            <ul>
            {% for tarea in lista %}
                <li>{{ tarea.descripcion }} (correo: {{ tarea.correo }})</li>
            {% endfor %}
            </ul>
        {% else %}
            <p>No hay tareas registradas.</p>
        {% endfor %}
    </div>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(debug=True)
