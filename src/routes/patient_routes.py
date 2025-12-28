from flask import Blueprint, request, jsonify
from src.extensions import db
from src.models.patient_model import Patient, Visit

patient_bp = Blueprint('patients', __name__)

@patient_bp.route('/patients', methods=['GET'])
def get_all_patients():
    try:
        patients = Patient.query.all()
        return jsonify([p.to_dict() for p in patients])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Get visits for this patient
        visits = Visit.query.filter_by(patient_id=patient_id)\
                           .order_by(Visit.visit_date.desc())\
                           .all()
        
        patient_data = patient.to_dict()
        patient_data['visits'] = [v.to_dict() for v in visits]
        
        return jsonify(patient_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/id-card/<string:id_card>', methods=['GET'])
def get_patient_by_id_card(id_card):
    try:
        patient = Patient.query.filter_by(id_card=id_card).first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        return jsonify(patient.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients', methods=['POST'])
def add_patient():
    try:
        data = request.get_json()
        
        # Validation
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        id_card = data.get('id_card')
        name = data.get('name')
        
        if not id_card or not name:
            return jsonify({'error': 'ID Card and Name are required'}), 400
        
        # Check duplicate
        if Patient.query.filter_by(id_card=id_card).first():
            return jsonify({'error': 'Patient with this ID Card already exists'}), 409
        
        # Create patient
        patient = Patient(
            id_card=id_card,
            name=name,
            default_charges=float(data.get('default_charges', 0)),
            free_visits_left=int(data.get('free_visits_left', 0))
        )
        
        db.session.add(patient)
        db.session.commit()
        
        return jsonify({
            'message': 'Patient created successfully',
            'patient': patient.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'name' in data:
            patient.name = data['name']
        if 'default_charges' in data:
            patient.default_charges = float(data['default_charges'])
        if 'free_visits_left' in data:
            patient.free_visits_left = int(data['free_visits_left'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Patient updated successfully',
            'patient': patient.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        db.session.delete(patient)
        db.session.commit()
        
        return jsonify({'message': 'Patient deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>/visits', methods=['POST'])
def add_visit(patient_id):
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        data = request.get_json()
        
        visit = Visit(
            patient_id=patient_id,
            visit_type=data.get('visit_type', 'Free Visit'),
            charges=float(data.get('charges', 0)),
            notes=data.get('notes', '')
        )
        
        # Update free visits if it's a free visit
        if visit.visit_type == 'Free Visit' and patient.free_visits_left > 0:
            patient.free_visits_left -= 1
        
        db.session.add(visit)
        db.session.commit()
        
        return jsonify({
            'message': 'Visit recorded successfully',
            'visit': visit.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/<int:patient_id>/visits', methods=['GET'])
def get_patient_visits(patient_id):
    try:
        visits = Visit.query.filter_by(patient_id=patient_id)\
                           .order_by(Visit.visit_date.desc())\
                           .all()
        return jsonify([v.to_dict() for v in visits])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/patients/search', methods=['GET'])
def search_patients():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify([])
        
        patients = Patient.query.filter(
            (Patient.name.ilike(f'%{query}%')) | 
            (Patient.id_card.ilike(f'%{query}%'))
        ).limit(20).all()
        
        return jsonify([p.to_dict() for p in patients])
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500