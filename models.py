from app import db
from datetime import datetime
import json

class PhoneAnalysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(20), nullable=False)
    formatted_number = db.Column(db.String(20))
    country_code = db.Column(db.String(10))
    country_name = db.Column(db.String(100))
    carrier = db.Column(db.String(100))
    line_type = db.Column(db.String(50))
    is_valid = db.Column(db.Boolean, default=False)
    social_media_data = db.Column(db.Text)  # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    batch_id = db.Column(db.Integer, db.ForeignKey('batch_analysis.id'), nullable=True)
    
    def get_social_media_data(self):
        """Return social media data as dictionary"""
        if self.social_media_data:
            try:
                return json.loads(self.social_media_data)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_social_media_data(self, data):
        """Set social media data from dictionary"""
        self.social_media_data = json.dumps(data)

class BatchAnalysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    batch_name = db.Column(db.String(100), nullable=False)
    total_numbers = db.Column(db.Integer, default=0)
    completed_numbers = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='pending')  # pending, processing, completed, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationship to phone analyses
    analyses = db.relationship('PhoneAnalysis', backref='batch', lazy=True)
