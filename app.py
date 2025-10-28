from flask import Flask
from config import Config
from models.database import create_tables

def create_app():
    app = Flask(__name__, template_folder='views')
    app.config.from_object(Config)

    from controllers.auth_controller import bp as auth_controller
    app.register_blueprint(auth_controller, url_prefix='/auth')

    from controllers.dashboard_controller import bp as dashboard_controller
    app.register_blueprint(dashboard_controller)

    from controllers.productos_controller import bp as productos_controller
    app.register_blueprint(productos_controller, url_prefix='/productos')

    from controllers.clientes_controller import bp as clientes_controller
    app.register_blueprint(clientes_controller, url_prefix='/clientes')

    from controllers.ventas_controller import bp as ventas_controller
    app.register_blueprint(ventas_controller, url_prefix='/ventas')

    from controllers.usuarios_controller import bp as usuarios_controller
    app.register_blueprint(usuarios_controller, url_prefix='/usuarios')
    

    with app.app_context():
        create_tables()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
