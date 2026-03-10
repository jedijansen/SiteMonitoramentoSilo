#app_controller.py
from flask import Flask, render_template, request
from controllers.login_controller import login
from models.db import db, instance
from models.iot.alert import Alert
from models.iot.sensors import Sensor
import json

from flask_mqtt import Mqtt
from flask_socketio import SocketIO
from datetime import datetime

alerts = []  # Shared list of alerts
socketio = SocketIO()
dados = [] 


def create_app():
    app = Flask(__name__,
                template_folder="./templates/",
                static_folder="./static/",
                root_path="./")
    app.register_blueprint(login, url_prefix='/')

    socketio.init_app(app)

    

    
    #MQTT
    app.config['MQTT_BROKER_URL'] = 'mqtt-dashboard.com'
    app.config['MQTT_BROKER_PORT'] = 1883
    app.config['MQTT_USERNAME'] = ''  # Set this item when you need to verify username and password
    app.config['MQTT_PASSWORD'] = ''  # Set this item when you need to verify username and password
    app.config['MQTT_KEEPALIVE'] = 5000  # Set KeepAlive time in seconds
    app.config['MQTT_TLS_ENABLED'] = False  # If your broker supports TLS, set it True
    #VARIAVEIS
    app.config['TEMPERATURE'] = 12
    app.config['HUMIDITY'] = 10
    #BANCO DE DADOS
    app.config['TESTING'] = False
    app.config['SECRET_KEY'] = 'generated-secrete-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = instance

    # topic_subscribe1 = "EGJ/local1/temperatura"
    topic_subscribe1 = "wokwi-weather9191"



    mqtt_client= Mqtt()
    mqtt_client.init_app(app)

    db.init_app(app)
    # Show login form
    @app.route('/')
    def index():
        sensores = {
            'Temperatura': app.config['TEMPERATURE'],
            'Humidade': app.config['HUMIDITY']
        }
        return render_template("index.html",sensores= sensores, alerts=alerts)

    # Handle login form submission



    
    @app.route('/history')
    def history():
        all_alerts = Alert.query.order_by(Alert.timestamp.desc()).limit(50).all()
        return render_template("history.html", alerts=all_alerts)


    @mqtt_client.on_connect()
    def handle_connect(client, userdata, flags, rc):
        if rc == 0:
            print('Broker Connected successfully')
            mqtt_client.subscribe(topic_subscribe1) # subscribe topic # subscribe topic
        else:
            print('Bad connection. Code:', rc)

    @mqtt_client.on_message()
    def handle_mqtt_message(client, userdata, message):
        with app.app_context():
            print(message.payload.decode())
            if message.topic == topic_subscribe1:
                try:
                    data = json.loads(message.payload.decode())
                    temp = data.get("temp")
                    humidity = data.get("humidity")

                    if temp is not None:
                        app.config['TEMPERATURE'] = temp
                    if humidity is not None:
                        app.config['HUMIDITY'] = humidity

                    socketio.emit('update_values', {
                        'temp': temp,
                        'humidity': humidity
                    })
                    sensor = Sensor.query.filter_by(topic=message.topic).first()


                    if sensor:


                        sensor.temperature = temp


                        sensor.humidity = humidity


                        sensor.timestamp = datetime.utcnow()


                        db.session.commit()


                    print("log1")
                    # Update alerts
                    alerts.clear()  # Clear previous alerts

                    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")

                    alerts_to_store = []

                    print("log2")

                    if temp is not None:
                        if temp > 30:
                            alert = Alert(alert_type="temp", message="🔥 Alerta de temperatura alta", value=f"{temp}°C")
                            alerts.append({"type": "temp", "msg": alert.message, "value": alert.value, "time": now_str})
                            alerts_to_store.append(alert)
                        elif temp < 10:
                            alert = Alert(alert_type="temp", message="❄️ Alerta de temperatura baixa", value=f"{temp}°C")
                            alerts.append({"type": "temp", "msg": alert.message, "value": alert.value, "time": now_str})
                            alerts_to_store.append(alert)


                    if humidity is not None:
                        if humidity < 14:
                            alert = Alert(alert_type = "hum",message ="💧 Alerta de humidade baixa: ",value =f"{humidity}%")
                            alerts.append({"type": "hum", "msg": alert.message, "value": alert.value, "time": now_str})
                            alerts_to_store.append(alert)
                        elif humidity > 85:
                            
                            alert = Alert(alert_type = "hum",message ="🌧️ Alerta de humidade alta: ",value =f"{humidity}%")
                            alerts.append({"type": "hum", "msg": alert.message, "value": alert.value, "time": now_str})
                            alerts_to_store.append(alert)
                    print("log3")
                    for alert in alerts_to_store:
                        db.session.add(alert)
                    if alerts_to_store:
                        db.session.commit()
                    socketio.emit('update_alerts', {'alerts': alerts})
                    print("log4")
                except Exception as e:
                    print("Error parsing JSON:", e)

    @mqtt_client.on_disconnect()
    def handle_disconnect(client, userdata, rc):
        print("Disconnected from broker")
    

    #dlcia
    print(app.url_map)
    
    return app, socketio
    