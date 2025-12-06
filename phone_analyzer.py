import phonenumbers
from phonenumbers import carrier, geocoder, timezone
from phonenumbers.phonenumberutil import number_type
import logging
from location_tracker import LocationTracker

logger = logging.getLogger(__name__)

class PhoneAnalyzer:
    """Phone number analysis utility class"""
    
    @staticmethod
    def parse_phone_number(phone_number, region=None):
        """Parse and validate phone number"""
        try:
            # Clean the input
            phone_number = phone_number.strip()
            
            # Parse the number
            parsed_number = phonenumbers.parse(phone_number, region)
            
            # Validate the number
            is_valid = phonenumbers.is_valid_number(parsed_number)
            
            return parsed_number, is_valid
        except phonenumbers.NumberParseException as e:
            logger.error(f"Error parsing phone number {phone_number}: {e}")
            return None, False
    
    @staticmethod
    def get_number_info(parsed_number, phone_number=None):
        """Get comprehensive information about a phone number"""
        if not parsed_number:
            return {}
        
        try:
            # Format the number
            formatted_international = phonenumbers.format_number(
                parsed_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL
            )
            formatted_e164 = phonenumbers.format_number(
                parsed_number, phonenumbers.PhoneNumberFormat.E164
            )
            formatted_national = phonenumbers.format_number(
                parsed_number, phonenumbers.PhoneNumberFormat.NATIONAL
            )
            
            # Get carrier information
            carrier_name = carrier.name_for_number(parsed_number, "en")
            
            # Get geographic information
            country_name = geocoder.description_for_number(parsed_number, "en")
            
            # Get timezone
            timezones = timezone.time_zones_for_number(parsed_number)
            
            # Get number type
            num_type = number_type(parsed_number)
            line_type = PhoneAnalyzer._get_line_type_description(num_type)
            
            # Country code
            country_code = f"+{parsed_number.country_code}"
            
            # Get location tracking data
            location_tracker = LocationTracker()
            location_data = location_tracker.track_location(phone_number, parsed_number)
            
            return {
                'formatted_international': formatted_international,
                'formatted_e164': formatted_e164,
                'formatted_national': formatted_national,
                'country_code': country_code,
                'country_name': country_name,
                'carrier': carrier_name or 'Unknown',
                'line_type': line_type,
                'timezones': list(timezones) if timezones else [],
                'is_possible': phonenumbers.is_possible_number(parsed_number),
                'is_valid': phonenumbers.is_valid_number(parsed_number),
                'location_data': location_data
            }
        except Exception as e:
            logger.error(f"Error getting number info: {e}")
            return {}
    
    @staticmethod
    def _get_line_type_description(num_type):
        """Convert number type enum to human-readable description"""
        type_map = {
            phonenumbers.PhoneNumberType.FIXED_LINE: 'Landline',
            phonenumbers.PhoneNumberType.MOBILE: 'Mobile',
            phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: 'Landline or Mobile',
            phonenumbers.PhoneNumberType.TOLL_FREE: 'Toll Free',
            phonenumbers.PhoneNumberType.PREMIUM_RATE: 'Premium Rate',
            phonenumbers.PhoneNumberType.SHARED_COST: 'Shared Cost',
            phonenumbers.PhoneNumberType.VOIP: 'VoIP',
            phonenumbers.PhoneNumberType.PERSONAL_NUMBER: 'Personal Number',
            phonenumbers.PhoneNumberType.PAGER: 'Pager',
            phonenumbers.PhoneNumberType.UAN: 'Universal Access Number',
            phonenumbers.PhoneNumberType.VOICEMAIL: 'Voicemail',
            phonenumbers.PhoneNumberType.UNKNOWN: 'Unknown'
        }
        return type_map.get(num_type, 'Unknown')
    
    @staticmethod
    def validate_phone_format(phone_number):
        """Validate phone number format and provide suggestions"""
        errors = []
        suggestions = []
        
        if not phone_number:
            errors.append("Phone number cannot be empty")
            return errors, suggestions
        
        phone_number = phone_number.strip()
        
        # Check basic format requirements
        if len(phone_number) < 7:
            errors.append("Phone number too short")
        
        if len(phone_number) > 15:
            errors.append("Phone number too long")
        
        # Check for valid characters
        valid_chars = set("0123456789+-() ")
        if not all(c in valid_chars for c in phone_number):
            errors.append("Phone number contains invalid characters")
            suggestions.append("Use only numbers, +, -, (, ), and spaces")
        
        # Suggest adding country code if missing
        if not phone_number.startswith('+') and not phone_number.startswith('00'):
            suggestions.append("Consider adding country code (e.g., +1 for US)")
        
        return errors, suggestions
