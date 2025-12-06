from flask import render_template, request, jsonify, flash, redirect, url_for, session
from app import app, db
from models import PhoneAnalysis, BatchAnalysis
from phone_analyzer import PhoneAnalyzer
from social_media_scanner import SocialMediaScanner
import json
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """Main page with phone number input"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_phone():
    """Analyze a single phone number"""
    phone_number = request.form.get('phone_number', '').strip()
    
    if not phone_number:
        flash('Please enter a phone number', 'error')
        return redirect(url_for('index'))
    
    # Validate input format
    errors, suggestions = PhoneAnalyzer.validate_phone_format(phone_number)
    if errors:
        for error in errors:
            flash(error, 'error')
        for suggestion in suggestions:
            flash(suggestion, 'info')
        return redirect(url_for('index'))
    
    try:
        # Parse and analyze the phone number
        parsed_number, is_valid = PhoneAnalyzer.parse_phone_number(phone_number)
        
        if not is_valid:
            flash('Invalid phone number format', 'error')
            return redirect(url_for('index'))
        
        # Get detailed information
        number_info = PhoneAnalyzer.get_number_info(parsed_number, phone_number)
        
        # Perform social media scan
        scanner = SocialMediaScanner()
        social_data = scanner.scan_phone_number(phone_number)
        osint_report = scanner.generate_osint_report(phone_number, number_info)
        
        # Save to database
        analysis = PhoneAnalysis(
            phone_number=phone_number,
            formatted_number=number_info.get('formatted_international', ''),
            country_code=number_info.get('country_code', ''),
            country_name=number_info.get('country_name', ''),
            carrier=number_info.get('carrier', ''),
            line_type=number_info.get('line_type', ''),
            is_valid=is_valid
        )
        analysis.set_social_media_data({
            'social_scan': social_data,
            'osint_report': osint_report
        })
        
        db.session.add(analysis)
        db.session.commit()
        
        # Store results in session for display
        session['analysis_results'] = {
            'id': analysis.id,
            'phone_number': phone_number,
            'number_info': number_info,
            'social_data': social_data,
            'osint_report': osint_report,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return redirect(url_for('results'))
        
    except Exception as e:
        logger.error(f"Error analyzing phone number {phone_number}: {e}")
        flash(f'Error analyzing phone number: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/results')
def results():
    """Display analysis results"""
    results_data = session.get('analysis_results')
    
    if not results_data:
        flash('No analysis results found', 'error')
        return redirect(url_for('index'))
    
    return render_template('results.html', results=results_data)

@app.route('/batch')
def batch_analysis():
    """Batch analysis page"""
    return render_template('batch.html')

@app.route('/batch/analyze', methods=['POST'])
def batch_analyze():
    """Process batch phone number analysis"""
    phone_numbers_text = request.form.get('phone_numbers', '').strip()
    batch_name = request.form.get('batch_name', f'Batch_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}')
    
    if not phone_numbers_text:
        flash('Please enter phone numbers to analyze', 'error')
        return redirect(url_for('batch_analysis'))
    
    # Parse phone numbers (one per line)
    phone_numbers = [line.strip() for line in phone_numbers_text.split('\n') if line.strip()]
    
    if not phone_numbers:
        flash('No valid phone numbers found', 'error')
        return redirect(url_for('batch_analysis'))
    
    if len(phone_numbers) > 100:  # Limit batch size
        flash('Maximum 100 numbers allowed per batch', 'error')
        return redirect(url_for('batch_analysis'))
    
    try:
        # Create batch record
        batch = BatchAnalysis(
            batch_name=batch_name,
            total_numbers=len(phone_numbers),
            status='processing'
        )
        db.session.add(batch)
        db.session.commit()
        
        # Process each number
        results = []
        scanner = SocialMediaScanner()
        
        for phone_number in phone_numbers:
            try:
                # Validate and analyze
                parsed_number, is_valid = PhoneAnalyzer.parse_phone_number(phone_number)
                
                if is_valid:
                    number_info = PhoneAnalyzer.get_number_info(parsed_number, phone_number)
                    social_data = scanner.scan_phone_number(phone_number)
                    
                    # Save individual analysis
                    analysis = PhoneAnalysis(
                        phone_number=phone_number,
                        formatted_number=number_info.get('formatted_international', ''),
                        country_code=number_info.get('country_code', ''),
                        country_name=number_info.get('country_name', ''),
                        carrier=number_info.get('carrier', ''),
                        line_type=number_info.get('line_type', ''),
                        is_valid=is_valid,
                        batch=batch
                    )
                    analysis.set_social_media_data({'social_scan': social_data})
                    db.session.add(analysis)
                    
                    results.append({
                        'phone_number': phone_number,
                        'status': 'success',
                        'data': number_info
                    })
                else:
                    results.append({
                        'phone_number': phone_number,
                        'status': 'invalid',
                        'error': 'Invalid phone number format'
                    })
                
                batch.completed_numbers += 1
                
            except Exception as e:
                logger.error(f"Error processing {phone_number}: {e}")
                results.append({
                    'phone_number': phone_number,
                    'status': 'error',
                    'error': str(e)
                })
        
        # Update batch status
        batch.status = 'completed'
        batch.completed_at = datetime.utcnow()
        db.session.commit()
        
        # Store results for display
        session['batch_results'] = {
            'batch_id': batch.id,
            'batch_name': batch_name,
            'results': results,
            'total': len(phone_numbers),
            'successful': len([r for r in results if r['status'] == 'success']),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        flash(f'Batch analysis completed: {len(results)} numbers processed', 'success')
        return redirect(url_for('batch_results'))
        
    except Exception as e:
        logger.error(f"Error in batch analysis: {e}")
        flash(f'Error processing batch: {str(e)}', 'error')
        return redirect(url_for('batch_analysis'))

@app.route('/batch/results')
def batch_results():
    """Display batch analysis results"""
    results_data = session.get('batch_results')
    
    if not results_data:
        flash('No batch results found', 'error')
        return redirect(url_for('batch_analysis'))
    
    return render_template('batch_results.html', results=results_data)

@app.route('/history')
def analysis_history():
    """Show analysis history"""
    recent_analyses = PhoneAnalysis.query.order_by(PhoneAnalysis.created_at.desc()).limit(50).all()
    recent_batches = BatchAnalysis.query.order_by(BatchAnalysis.created_at.desc()).limit(20).all()
    
    return render_template('history.html', 
                         analyses=recent_analyses, 
                         batches=recent_batches)

@app.route('/export/<int:analysis_id>')
def export_analysis(analysis_id):
    """Export analysis results"""
    analysis = PhoneAnalysis.query.get_or_404(analysis_id)
    
    export_data = {
        'phone_number': analysis.phone_number,
        'formatted_number': analysis.formatted_number,
        'country_code': analysis.country_code,
        'country_name': analysis.country_name,
        'carrier': analysis.carrier,
        'line_type': analysis.line_type,
        'is_valid': analysis.is_valid,
        'social_media_data': analysis.get_social_media_data(),
        'analyzed_at': analysis.created_at.isoformat()
    }
    
    return jsonify(export_data)

@app.route('/api/validate', methods=['POST'])
def api_validate_number():
    """API endpoint for real-time validation"""
    data = request.get_json()
    phone_number = data.get('phone_number', '').strip()
    
    if not phone_number:
        return jsonify({'valid': False, 'error': 'No phone number provided'})
    
    try:
        errors, suggestions = PhoneAnalyzer.validate_phone_format(phone_number)
        parsed_number, is_valid = PhoneAnalyzer.parse_phone_number(phone_number)
        
        response = {
            'valid': is_valid and not errors,
            'errors': errors,
            'suggestions': suggestions
        }
        
        if is_valid:
            number_info = PhoneAnalyzer.get_number_info(parsed_number, phone_number)
            response['preview'] = {
                'formatted': number_info.get('formatted_international', ''),
                'country': number_info.get('country_name', ''),
                'line_type': number_info.get('line_type', '')
            }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'valid': False, 'error': str(e)})

@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    db.session.rollback()
    return render_template('500.html'), 500
