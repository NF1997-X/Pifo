import phonenumbers
from phonenumbers import geocoder, timezone
import logging
from datetime import datetime
import pytz

logger = logging.getLogger(__name__)

class LocationTracker:
    """Phone number location tracking and geographic analysis"""
    
    # US/Canada area code to location mapping (major cities and regions)
    US_AREA_CODES = {
        '212': {'city': 'New York', 'state': 'NY', 'lat': 40.7128, 'lon': -74.0060},
        '213': {'city': 'Los Angeles', 'state': 'CA', 'lat': 34.0522, 'lon': -118.2437},
        '310': {'city': 'Los Angeles', 'state': 'CA', 'lat': 34.0522, 'lon': -118.2437},
        '312': {'city': 'Chicago', 'state': 'IL', 'lat': 41.8781, 'lon': -87.6298},
        '415': {'city': 'San Francisco', 'state': 'CA', 'lat': 37.7749, 'lon': -122.4194},
        '202': {'city': 'Washington', 'state': 'DC', 'lat': 38.9072, 'lon': -77.0369},
        '305': {'city': 'Miami', 'state': 'FL', 'lat': 25.7617, 'lon': -80.1918},
        '404': {'city': 'Atlanta', 'state': 'GA', 'lat': 33.7490, 'lon': -84.3880},
        '512': {'city': 'Austin', 'state': 'TX', 'lat': 30.2672, 'lon': -97.7431},
        '617': {'city': 'Boston', 'state': 'MA', 'lat': 42.3601, 'lon': -71.0589},
        '206': {'city': 'Seattle', 'state': 'WA', 'lat': 47.6062, 'lon': -122.3321},
        '303': {'city': 'Denver', 'state': 'CO', 'lat': 39.7392, 'lon': -104.9903},
        '215': {'city': 'Philadelphia', 'state': 'PA', 'lat': 39.9526, 'lon': -75.1652},
        '702': {'city': 'Las Vegas', 'state': 'NV', 'lat': 36.1699, 'lon': -115.1398},
        '602': {'city': 'Phoenix', 'state': 'AZ', 'lat': 33.4484, 'lon': -112.0740},
        '713': {'city': 'Houston', 'state': 'TX', 'lat': 29.7604, 'lon': -95.3698},
        '214': {'city': 'Dallas', 'state': 'TX', 'lat': 32.7767, 'lon': -96.7970},
        '503': {'city': 'Portland', 'state': 'OR', 'lat': 45.5152, 'lon': -122.6784},
        '612': {'city': 'Minneapolis', 'state': 'MN', 'lat': 44.9778, 'lon': -93.2650},
        '313': {'city': 'Detroit', 'state': 'MI', 'lat': 42.3314, 'lon': -83.0458},
        '216': {'city': 'Cleveland', 'state': 'OH', 'lat': 41.4993, 'lon': -81.6944},
        '314': {'city': 'St. Louis', 'state': 'MO', 'lat': 38.6270, 'lon': -90.1994},
        '407': {'city': 'Orlando', 'state': 'FL', 'lat': 28.5383, 'lon': -81.3792},
        '510': {'city': 'Oakland', 'state': 'CA', 'lat': 37.8044, 'lon': -122.2712},
        '619': {'city': 'San Diego', 'state': 'CA', 'lat': 32.7157, 'lon': -117.1611},
        '718': {'city': 'Brooklyn', 'state': 'NY', 'lat': 40.6782, 'lon': -73.9442},
        '347': {'city': 'Brooklyn', 'state': 'NY', 'lat': 40.6782, 'lon': -73.9442},
        '646': {'city': 'Manhattan', 'state': 'NY', 'lat': 40.7831, 'lon': -73.9712},
        '818': {'city': 'Los Angeles', 'state': 'CA', 'lat': 34.0522, 'lon': -118.2437},
        '516': {'city': 'Long Island', 'state': 'NY', 'lat': 40.7891, 'lon': -73.1350},
        '281': {'city': 'Houston', 'state': 'TX', 'lat': 29.7604, 'lon': -95.3698},
        '555': {'city': 'Demo Location', 'state': 'XX', 'lat': 40.7128, 'lon': -74.0060},
    }
    
    # Country code to approximate center coordinates
    COUNTRY_COORDINATES = {
        '1': {'country': 'United States/Canada', 'lat': 39.8283, 'lon': -98.5795},
        '44': {'country': 'United Kingdom', 'lat': 51.5074, 'lon': -0.1278},
        '33': {'country': 'France', 'lat': 48.8566, 'lon': 2.3522},
        '49': {'country': 'Germany', 'lat': 52.5200, 'lon': 13.4050},
        '39': {'country': 'Italy', 'lat': 41.9028, 'lon': 12.4964},
        '34': {'country': 'Spain', 'lat': 40.4168, 'lon': -3.7038},
        '81': {'country': 'Japan', 'lat': 35.6762, 'lon': 139.6503},
        '86': {'country': 'China', 'lat': 39.9042, 'lon': 116.4074},
        '91': {'country': 'India', 'lat': 28.6139, 'lon': 77.2090},
        '61': {'country': 'Australia', 'lat': -25.2744, 'lon': 133.7751},
        '55': {'country': 'Brazil', 'lat': -14.2350, 'lon': -51.9253},
        '52': {'country': 'Mexico', 'lat': 19.4326, 'lon': -99.1332},
        '7': {'country': 'Russia', 'lat': 55.7558, 'lon': 37.6173},
        '82': {'country': 'South Korea', 'lat': 37.5665, 'lon': 126.9780},
        '27': {'country': 'South Africa', 'lat': -25.7479, 'lon': 28.2293},
    }
    
    def __init__(self):
        """Initialize location tracker"""
        self.logger = logging.getLogger(__name__)
    
    def track_location(self, phone_number, parsed_number=None):
        """
        Comprehensive location tracking for a phone number
        
        Args:
            phone_number: Original phone number string
            parsed_number: Parsed phonenumbers.PhoneNumber object (optional)
        
        Returns:
            Dictionary with location tracking data
        """
        if not parsed_number:
            try:
                parsed_number = phonenumbers.parse(phone_number, None)
            except Exception as e:
                logger.error(f"Error parsing number for location tracking: {e}")
                return self._get_empty_location_data()
        
        location_data = {
            'coordinates': None,
            'area_info': None,
            'geographic_data': None,
            'timezone_data': None,
            'precision': 'unknown',
            'location_type': 'unknown',
            'map_zoom': 4
        }
        
        # Get basic geographic information from phonenumbers library
        location_data['geographic_data'] = self._get_geographic_data(parsed_number)
        
        # Get timezone information
        location_data['timezone_data'] = self._get_timezone_data(parsed_number)
        
        # Try to get precise coordinates
        coordinates = self._get_coordinates(parsed_number, phone_number)
        if coordinates:
            location_data['coordinates'] = coordinates
            location_data['precision'] = coordinates.get('precision', 'low')
            location_data['map_zoom'] = coordinates.get('zoom', 4)
        
        # Get area/region information
        area_info = self._get_area_info(parsed_number, phone_number)
        if area_info:
            location_data['area_info'] = area_info
            location_data['location_type'] = area_info.get('type', 'unknown')
        
        return location_data
    
    def _get_geographic_data(self, parsed_number):
        """Extract geographic data from phone number"""
        try:
            description = geocoder.description_for_number(parsed_number, "en")
            country_code = f"+{parsed_number.country_code}"
            
            return {
                'description': description,
                'country_code': country_code,
                'region': description if description else 'Unknown'
            }
        except Exception as e:
            logger.debug(f"Error getting geographic data: {e}")
            return {'description': 'Unknown', 'country_code': '', 'region': 'Unknown'}
    
    def _get_timezone_data(self, parsed_number):
        """Get timezone information"""
        try:
            timezones = timezone.time_zones_for_number(parsed_number)
            
            if not timezones:
                return {'timezones': [], 'current_time': None}
            
            # Get current time in first timezone
            tz_data = {
                'timezones': list(timezones),
                'current_time': None,
                'utc_offset': None
            }
            
            if timezones:
                try:
                    tz = pytz.timezone(timezones[0])
                    current_time = datetime.now(tz)
                    tz_data['current_time'] = current_time.strftime('%Y-%m-%d %H:%M:%S %Z')
                    tz_data['utc_offset'] = current_time.strftime('%z')
                except Exception as e:
                    logger.debug(f"Error getting current time for timezone: {e}")
            
            return tz_data
        except Exception as e:
            logger.debug(f"Error getting timezone data: {e}")
            return {'timezones': [], 'current_time': None}
    
    def _get_coordinates(self, parsed_number, phone_number):
        """Get geographic coordinates for the phone number"""
        try:
            country_code = str(parsed_number.country_code)
            
            # For US/Canada numbers, try area code lookup
            if country_code == '1':
                national_number = str(parsed_number.national_number)
                if len(national_number) >= 3:
                    area_code = national_number[:3]
                    
                    if area_code in self.US_AREA_CODES:
                        area_data = self.US_AREA_CODES[area_code]
                        return {
                            'latitude': area_data['lat'],
                            'longitude': area_data['lon'],
                            'precision': 'city',
                            'zoom': 10,
                            'source': 'area_code_database'
                        }
            
            # Fallback to country-level coordinates
            if country_code in self.COUNTRY_COORDINATES:
                country_data = self.COUNTRY_COORDINATES[country_code]
                return {
                    'latitude': country_data['lat'],
                    'longitude': country_data['lon'],
                    'precision': 'country',
                    'zoom': 4,
                    'source': 'country_database'
                }
            
            return None
            
        except Exception as e:
            logger.debug(f"Error getting coordinates: {e}")
            return None
    
    def _get_area_info(self, parsed_number, phone_number):
        """Get detailed area information"""
        try:
            country_code = str(parsed_number.country_code)
            
            # For US/Canada numbers
            if country_code == '1':
                national_number = str(parsed_number.national_number)
                if len(national_number) >= 3:
                    area_code = national_number[:3]
                    
                    if area_code in self.US_AREA_CODES:
                        area_data = self.US_AREA_CODES[area_code]
                        return {
                            'area_code': area_code,
                            'city': area_data['city'],
                            'state': area_data['state'],
                            'type': 'city',
                            'coverage': f"{area_data['city']}, {area_data['state']}"
                        }
                
                return {
                    'area_code': national_number[:3] if len(national_number) >= 3 else 'Unknown',
                    'type': 'regional',
                    'coverage': 'United States/Canada'
                }
            
            # For other countries, use geocoder description
            description = geocoder.description_for_number(parsed_number, "en")
            return {
                'type': 'country',
                'region': description,
                'coverage': description
            }
            
        except Exception as e:
            logger.debug(f"Error getting area info: {e}")
            return None
    
    def _get_empty_location_data(self):
        """Return empty location data structure"""
        return {
            'coordinates': None,
            'area_info': None,
            'geographic_data': {'description': 'Unknown', 'country_code': '', 'region': 'Unknown'},
            'timezone_data': {'timezones': [], 'current_time': None},
            'precision': 'unknown',
            'location_type': 'unknown',
            'map_zoom': 2
        }
    
    def get_distance_estimate(self, lat1, lon1, lat2, lon2):
        """Calculate approximate distance between two coordinates (in km)"""
        from math import radians, cos, sin, asin, sqrt
        
        # Haversine formula
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        km = 6371 * c
        return round(km, 2)
