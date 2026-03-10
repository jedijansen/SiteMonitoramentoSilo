#app.py
from controllers.app_controller import create_app, socketio   
from utils.create_db import create_db


from flask_mqtt import Mqtt
if __name__ == '__main__':
    
    app, socketio = create_app()
    create_db(app)
    socketio.run(app,host='0.0.0.0', port=8080, debug=True)
