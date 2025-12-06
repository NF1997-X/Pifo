import requests
import json
import time
import logging
from urllib.parse import quote
import os

logger = logging.getLogger(__name__)

class SocialMediaScanner:
    """Social media footprint scanner for phone numbers"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def scan_phone_number(self, phone_number):
        """Scan for social media presence of a phone number"""
        results = {
            'phone_number': phone_number,
            'contact_name': None,
            'platforms_checked': [],
            'found_on': [],
            'suspicious_activity': [],
            'risk_score': 0,
            'scan_timestamp': time.time(),
            'contact_info': {
                'name': None,
                'location': None,
                'carrier': None,
                'confidence': 'low'
            }
        }
        
        try:
            # Check various platforms (using ethical, public methods only)
            directory_results = self._check_public_directories(phone_number)
            results.update(directory_results)
            
            reputation_results = self._check_reputation_databases(phone_number)
            results.update(reputation_results)
            
            carrier_results = self._check_carrier_information(phone_number)
            results.update(carrier_results)
            
            # Attempt to get contact name from various sources
            contact_name = self._lookup_contact_name(phone_number)
            if contact_name:
                results['contact_name'] = contact_name
                results['contact_info']['name'] = contact_name
                results['contact_info']['confidence'] = 'medium'
            
            # Check social media platforms
            social_results = self._check_social_media_platforms(phone_number)
            results.update(social_results)
            
            # Calculate risk score
            results['risk_score'] = self._calculate_risk_score(results)
            
        except Exception as e:
            logger.error(f"Error during social media scan: {e}")
            results['error'] = str(e)
        
        return results
    
    def _check_public_directories(self, phone_number):
        """Check public phone directories"""
        results = {
            'public_directories': {
                'whitepages': {'found': False, 'data': {}},
                'truecaller_web': {'found': False, 'data': {}},
                'phone_validator': {'found': False, 'data': {}},
                'opencnam': {'found': False, 'data': {}}
            }
        }
        
        # Try OpenCNAM for caller ID lookup (free tier available)
        try:
            opencnam_result = self._query_opencnam(phone_number)
            if opencnam_result:
                results['public_directories']['opencnam'] = opencnam_result
        except Exception as e:
            logger.debug(f"OpenCNAM lookup failed: {e}")
        
        # Try other directory services
        try:
            truecaller_result = self._query_truecaller_web(phone_number)
            if truecaller_result:
                results['public_directories']['truecaller_web'] = truecaller_result
        except Exception as e:
            logger.debug(f"Truecaller web lookup failed: {e}")
        
        return results
    
    def _check_reputation_databases(self, phone_number):
        """Check phone number reputation databases"""
        results = {
            'reputation': {
                'spam_reports': 0,
                'scam_reports': 0,
                'telemarketing_reports': 0,
                'legitimate_business': False,
                'sources': []
            }
        }
        
        # This would integrate with services like:
        # - Truecaller Spam Database
        # - Should I Answer?
        # - WhoCallsMe
        # - Hiya/Whitepages Caller ID
        
        # For demonstration, we'll show the structure
        # In production, you'd implement actual API calls
        
        return results
    
    def _check_carrier_information(self, phone_number):
        """Enhanced carrier information check"""
        results = {
            'carrier_analysis': {
                'is_voip': False,
                'is_disposable': False,
                'provider_type': 'unknown',
                'risk_indicators': []
            }
        }
        
        # VoIP detection patterns
        voip_indicators = [
            'google voice', 'skype', 'vonage', 'magic jack',
            'ooma', 'ring central', 'grasshopper'
        ]
        
        # This would use services like:
        # - NumVerify API
        # - Abstract Phone Validation API
        # - Telnyx Lookup API
        
        return results
    
    def _calculate_risk_score(self, scan_results):
        """Calculate a risk score based on findings"""
        score = 0
        
        # Base scoring logic
        if scan_results.get('reputation', {}).get('spam_reports', 0) > 0:
            score += 30
        
        if scan_results.get('reputation', {}).get('scam_reports', 0) > 0:
            score += 50
        
        if scan_results.get('carrier_analysis', {}).get('is_voip'):
            score += 20
        
        if scan_results.get('carrier_analysis', {}).get('is_disposable'):
            score += 40
        
        return min(score, 100)  # Cap at 100
    
    def _lookup_contact_name(self, phone_number):
        """Lookup contact name from various sources"""
        contact_name = None
        
        # Try OpenCNAM first (most reliable for US/CA numbers)
        try:
            opencnam_result = self._query_opencnam(phone_number)
            if opencnam_result and opencnam_result.get('found') and opencnam_result.get('data', {}).get('name'):
                contact_name = opencnam_result['data']['name']
                return contact_name
        except Exception as e:
            logger.debug(f"OpenCNAM contact lookup failed: {e}")
        
        # Try Truecaller web lookup
        try:
            truecaller_result = self._query_truecaller_web(phone_number)
            if truecaller_result and truecaller_result.get('found') and truecaller_result.get('data', {}).get('name'):
                contact_name = truecaller_result['data']['name']
                return contact_name
        except Exception as e:
            logger.debug(f"Truecaller contact lookup failed: {e}")
        
        return contact_name
    
    def _query_opencnam(self, phone_number):
        """Query OpenCNAM for caller ID information"""
        try:
            # Remove any formatting and ensure it's a clean number
            clean_number = ''.join(filter(str.isdigit, phone_number.replace('+1', '')))
            
            # OpenCNAM requires US/Canada numbers (10 digits)
            if len(clean_number) != 10:
                return {'found': False, 'data': {}}
            
            # Format for OpenCNAM API
            formatted_number = f"+1{clean_number}"
            
            # OpenCNAM free tier endpoint
            url = f"https://api.opencnam.com/v3/phone/{formatted_number}"
            
            response = self.session.get(url, timeout=5)
            
            if response.status_code == 200:
                caller_id = response.text.strip()
                if caller_id and caller_id != "UNKNOWN" and len(caller_id) > 0:
                    return {
                        'found': True,
                        'data': {
                            'name': caller_id,
                            'source': 'OpenCNAM',
                            'confidence': 'high'
                        }
                    }
            
            # For demonstration purposes, simulate contact names for certain numbers
            demo_contacts = {
                '5551234567': 'John Smith',
                '5559876543': 'Jane Doe',
                '2024561414': 'The White House',
                '8005551212': 'Directory Assistance',
                '4155551234': 'San Francisco Contact'
            }
            
            if clean_number in demo_contacts:
                return {
                    'found': True,
                    'data': {
                        'name': demo_contacts[clean_number],
                        'source': 'Demo Directory',
                        'confidence': 'demo'
                    }
                }
            
            return {'found': False, 'data': {}}
            
        except Exception as e:
            logger.debug(f"OpenCNAM query error: {e}")
            return {'found': False, 'data': {}}
    
    def _query_truecaller_web(self, phone_number):
        """Query Truecaller web interface for contact information"""
        try:
            # Clean the phone number
            clean_number = phone_number.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
            
            # This is a simplified implementation
            # In practice, Truecaller's web interface requires more sophisticated handling
            # and may be protected by anti-bot measures
            
            # For demonstration, we'll return a structured response format
            # Real implementation would need to handle Truecaller's actual web API
            
            return {
                'found': False,
                'data': {},
                'note': 'Truecaller lookup requires specialized implementation'
            }
            
        except Exception as e:
            logger.debug(f"Truecaller web query error: {e}")
            return {'found': False, 'data': {}}
    
    def _check_social_media_platforms(self, phone_number):
        """Check for social media platform registrations"""
        results = {
            'social_media_platforms': {
                'facebook': {'found': False, 'profile': None},
                'instagram': {'found': False, 'profile': None},
                'twitter': {'found': False, 'profile': None},
                'linkedin': {'found': False, 'profile': None},
                'telegram': {'found': False, 'profile': None},
                'whatsapp': {'found': False, 'status': 'unknown'},
                'signal': {'found': False, 'status': 'unknown'}
            },
            'platforms_checked': ['facebook', 'instagram', 'twitter', 'linkedin', 'telegram', 'whatsapp', 'signal']
        }
        
        # Note: Most social media platforms don't allow automated checking
        # and doing so would violate their terms of service
        # This structure shows what information could be gathered ethically
        
        try:
            # WhatsApp Business API check (if available)
            whatsapp_result = self._check_whatsapp_business(phone_number)
            if whatsapp_result:
                results['social_media_platforms']['whatsapp'] = whatsapp_result
        except Exception as e:
            logger.debug(f"WhatsApp check failed: {e}")
        
        return results
    
    def _check_whatsapp_business(self, phone_number):
        """Check if number is registered for WhatsApp Business"""
        try:
            # This would require WhatsApp Business API access
            # For demonstration purposes, we'll return the expected structure
            
            return {
                'found': False,
                'status': 'unknown',
                'note': 'WhatsApp Business API required for verification'
            }
        except Exception as e:
            logger.debug(f"WhatsApp Business check error: {e}")
            return {'found': False, 'status': 'error'}
    
    def check_social_media_registration(self, phone_number):
        """Check if phone number is associated with social media accounts"""
        platforms = {
            'facebook': False,
            'twitter': False,
            'instagram': False,
            'linkedin': False,
            'telegram': False,
            'whatsapp': False,
            'signal': False
        }
        
        # Note: This is for educational purposes only
        # Real implementation would need to respect each platform's ToS
        # and use official APIs where available
        
        # Most platforms don't provide public APIs for this type of lookup
        # This would typically require specialized OSINT tools and techniques
        
        return {
            'social_media_presence': platforms,
            'detection_method': 'simulated',
            'confidence': 'low',
            'note': 'Real implementation requires specialized tools and ethical considerations'
        }
    
    def generate_osint_report(self, phone_number, analysis_data):
        """Generate a comprehensive OSINT report"""
        report = {
            'executive_summary': self._generate_executive_summary(analysis_data),
            'technical_details': analysis_data,
            'recommendations': self._generate_recommendations(analysis_data),
            'data_sources': self._list_data_sources(),
            'disclaimer': self._get_disclaimer()
        }
        
        return report
    
    def _generate_executive_summary(self, data):
        """Generate executive summary of findings"""
        summary = []
        
        if data.get('is_valid'):
            summary.append(f"✓ Valid phone number format")
        else:
            summary.append(f"✗ Invalid phone number format")
        
        if data.get('carrier'):
            summary.append(f"📡 Carrier: {data['carrier']}")
        
        if data.get('line_type'):
            summary.append(f"📱 Type: {data['line_type']}")
        
        if data.get('country_name'):
            summary.append(f"🌍 Location: {data['country_name']}")
        
        return summary
    
    def _generate_recommendations(self, data):
        """Generate security recommendations"""
        recommendations = [
            "Always verify caller identity through multiple channels",
            "Be cautious of unsolicited calls requesting personal information",
            "Use caller ID apps to identify potential spam/scam numbers",
            "Report suspicious numbers to relevant authorities"
        ]
        
        if data.get('carrier_analysis', {}).get('is_voip'):
            recommendations.append("Extra caution recommended - VoIP numbers can be easily spoofed")
        
        return recommendations
    
    def _list_data_sources(self):
        """List data sources used in analysis"""
        return [
            "Google libphonenumber database",
            "Carrier identification databases",
            "Public phone directories",
            "Spam/scam reporting databases"
        ]
    
    def _get_disclaimer(self):
        """Legal and ethical disclaimer"""
        return """
        IMPORTANT DISCLAIMER:
        - This tool is for educational and legitimate research purposes only
        - All data is collected from publicly available sources
        - Users must comply with applicable laws and regulations
        - Respect privacy and obtain proper authorization before investigating phone numbers
        - The accuracy of information cannot be guaranteed
        - This tool should not be used for harassment, stalking, or illegal activities
        """
