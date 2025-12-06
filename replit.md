# PhoneInfoga - Phone Number OSINT Analysis Tool

## Overview

PhoneInfoga is a comprehensive Phone Number Open Source Intelligence (OSINT) analysis tool built with Flask. The application provides detailed phone number validation, carrier information lookup, geographic analysis, and social media footprint scanning. It supports both single phone number analysis and batch processing capabilities, with a web-based interface for easy interaction and comprehensive reporting.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web application with modular structure
- **Database**: SQLAlchemy ORM with SQLite as default (configurable via DATABASE_URL environment variable)
- **Models**: Two main entities - PhoneAnalysis for individual phone analysis results and BatchAnalysis for bulk processing operations
- **Phone Analysis Engine**: Custom PhoneAnalyzer class using the phonenumbers library for parsing, validation, and carrier/geographic information extraction
- **Social Media Scanner**: SocialMediaScanner class for OSINT research across various platforms using ethical public methods
- **CORS Support**: Enabled for cross-origin requests to support potential frontend separation

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 dark theme
- **UI Framework**: Bootstrap 5 with Font Awesome icons for consistent dark-themed interface
- **JavaScript**: Vanilla JavaScript with utility functions for form validation, phone number formatting, and loading states
- **Responsive Design**: Mobile-first approach with Bootstrap grid system

### Data Storage
- **Primary Database**: SQLite for development with PostgreSQL support via environment configuration
- **Phone Analysis Storage**: Comprehensive phone number metadata including validation status, carrier info, geographic data, and social media findings stored as JSON
- **Batch Processing**: Separate table for tracking bulk analysis operations with status monitoring and completion tracking

### Core Features
- **Single Phone Analysis**: Real-time validation and comprehensive OSINT research
- **Batch Processing**: Support for analyzing up to 100 phone numbers simultaneously
- **Analysis History**: Persistent storage of all analysis results with timestamp tracking
- **Export Functionality**: Results export capability for external reporting
- **Risk Assessment**: Automated risk scoring based on analysis findings

## External Dependencies

### Core Libraries
- **Flask**: Web framework with SQLAlchemy ORM for database operations
- **phonenumbers**: Google's libphonenumber Python port for phone number parsing, validation, and metadata extraction
- **requests**: HTTP client for social media platform scanning and external API integrations

### Frontend Dependencies
- **Bootstrap 5**: CSS framework with dark theme for consistent UI styling
- **Font Awesome 6**: Icon library for enhanced visual interface
- **CDN-delivered assets**: External hosting for CSS and JavaScript libraries

### Optional Integrations
- **PostgreSQL**: Production database support via DATABASE_URL environment variable
- **External OSINT APIs**: Social media scanning capabilities designed to integrate with various public APIs and reputation databases
- **Export Services**: Extensible architecture for multiple export formats (JSON, CSV, PDF)

### Environment Configuration
- **Database**: Configurable via DATABASE_URL (defaults to SQLite)
- **Session Security**: SESSION_SECRET environment variable for secure session management
- **Development/Production**: Debug mode and host configuration for different deployment environments