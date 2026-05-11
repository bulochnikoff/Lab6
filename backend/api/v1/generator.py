from flask import Blueprint, request, jsonify
from database import db, SensorReading   # правильный импорт модели
from datetime import datetime
from marshmallow import Schema, fields, validate

# Схема для валидации
class GeneratorDataSchema(Schema):
    sensor_id = fields.String(required=True, validate=validate.Length(min=1))
    value = fields.Float(required=True)
    timestamp = fields.DateTime(required=True)
    location = fields.Dict(required=True, keys=fields.Str(), values=fields.Float())

bp = Blueprint('generator', __name__, url_prefix='/api/v1/generator')

@bp.route('/data', methods=['POST'])
def receive_data():
    data = request.get_json()
    schema = GeneratorDataSchema()
    errors = schema.validate(data)
    if errors:
        return jsonify({"errors": errors}), 400

    timestamp = data['timestamp']
    if isinstance(timestamp, str):
        try:
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except:
            return jsonify({"error": "Invalid timestamp"}), 400

    reading = SensorReading(
        sensor_id=data['sensor_id'],
        value=data['value'],
        timestamp=timestamp,
        lat=data['location']['lat'],
        lon=data['location']['lon']
    )
    db.session.add(reading)
    db.session.commit()
    return jsonify({"status": "success"}), 201