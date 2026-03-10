from flask import Blueprint, request, render_template, redirect, url_for
sensors = Blueprint("sensors", __name__ , template_folder="templates")
sensores = {'T1': 22, 'T2': 3, 'T3': 45}
@sensors.route('/register_sensors')
def register_sensors():
    return render_template("register_sensors.html")
@sensors.route('/list_sensors')
def list_sensors():
    global sensores
    return render_template("sensor.html", devices=users)
@sensors.route('/add_sensor',methods=['GET','POST'])
def add_sensor():
    global sensores
    if request.method == 'POST':
        id = request.form['id']
        valor = request.form['valor']
    else:
        id = request.args.get('user', None)
        valor = request.args.get('password', None)
    sensores[id] = valor
    return render_template("sensor.html", sensores=sensores)
@sensors.route('/remove_user')
def remove_sensor():
    return render_template("remove_sensors.html",sensores=sensores)
@sensors.route('/del_user', methods=['GET','POST'])
def del_sensor():
    global sensores
    if request.method == 'POST':
        print(request.form)
        sensor = request.form['id']
    else:
        sensor = request.args.get('id', None)
        sensores.pop(sensor)
    return render_template("sensors.html",
    sensores=sensores)