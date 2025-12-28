from flask import Flask, jsonify
from src.extensions import db

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/clinic_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db.init_app(app)

@app.route('/')
def home():
    return jsonify({
        "app": "Clinic Management System",
        "version": "1.0.0",
        "status": "running",
        "message": "Welcome to ClinicCare Pro API",
        "endpoints": {
            "patients": {
                "get_all": "GET /api/admin/patients",
                "get_one": "GET /api/admin/patients/<id>",
                "create": "POST /api/admin/patients",
                "update": "PUT /api/admin/patients/<id>",
                "delete": "DELETE /api/admin/patients/<id>",
                "search_by_id_card": "GET /api/admin/patients/id-card/<id_card>"
            },
            "visits": {
                "add_visit": "POST /api/admin/patients/<id>/visits",
                "get_visits": "GET /api/admin/patients/<id>/visits"
            }
        }
    })

from src.routes.patient_routes import patient_bp
app.register_blueprint(patient_bp, url_prefix='/api/admin')

from src.models.patient_model import Patient, Visit

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
    
    print("Server running at http://localhost:5000")
    app.run(debug=True, port=5000)