from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os
import sys
import time
import threading
import webbrowser
from threading import Timer


def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


app = Flask(__name__,
            template_folder=resource_path('templates'),
            static_folder=resource_path('static'))

# Настройка базы данных
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'todo.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)


# Логика автоматического выключения (Heartbeat)
last_heartbeat = time.time()


@app.route('/heartbeat', methods=['POST'])
def heartbeat():
    global last_heartbeat
    last_heartbeat = time.time()
    return 'OK', 200


def watchdog():
    global last_heartbeat
    while True:
        time.sleep(5)
        # Если сигналов нет более 15 секунд — завершаем процесс
        if time.time() - last_heartbeat > 15:
            os._exit(0)


@app.route('/')
def index():
    global last_heartbeat
    last_heartbeat = time.time()
    tasks = Task.query.all()
    return render_template('index.html', tasks=tasks)


@app.route('/add', methods=['POST'])
def add_task():
    task_text = request.form.get('content')
    if task_text:
        new_task = Task(content=task_text)
        db.session.add(new_task)
        db.session.commit()
    return redirect(url_for('index'))


@app.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('index'))


def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    # Запуск фонового потока-наблюдателя
    threading.Thread(target=watchdog, daemon=True).start()

    Timer(1, open_browser).start()
    #app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
    #изменить 92 на 93 строку, если необходим планировщик в локальной сети (для компании / семьи)
    #для локальнй сети - 1 устройство запускает исполняемый файл (становится сервером), остальные подлючаются на http://<ip-сервера>:5000