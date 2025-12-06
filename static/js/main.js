// PhoneInfoga - Main JavaScript functionality

// Global configuration
const PhoneInfoga = {
    config: {
        maxBatchSize: 100,
        apiEndpoint: '/api',
        debounceDelay: 500
    },
    
    // Utility functions
    utils: {
        // Debounce function for input validation
        debounce: function(func, wait) {
            let timeout;
            return function executedFunction(...args) {
                const later = () => {
                    clearTimeout(timeout);
                    func(...args);
                };
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
            };
        },
        
        // Format phone number for display
        formatPhoneNumber: function(number) {
            // Simple formatting for display
            return number.replace(/(\+\d{1,3})(\d{3})(\d{3})(\d{4})/, '$1 $2-$3-$4');
        },
        
        // Validate phone number format
        isValidPhoneFormat: function(number) {
            // Basic regex for phone number validation
            const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
            const cleanNumber = number.replace(/[\s\-\(\)]/g, '');
            return phoneRegex.test(cleanNumber);
        },
        
        // Clean phone number input
        cleanPhoneNumber: function(number) {
            return number.replace(/[^\+\d]/g, '');
        },
        
        // Show loading state
        showLoading: function(element, text = 'Loading...') {
            const originalContent = element.innerHTML;
            element.innerHTML = `<i class="spinner-border spinner-border-sm"></i> ${text}`;
            element.disabled = true;
            return originalContent;
        },
        
        // Hide loading state
        hideLoading: function(element, originalContent) {
            element.innerHTML = originalContent;
            element.disabled = false;
        },
        
        // Show notification
        showNotification: function(message, type = 'info') {
            const alertDiv = document.createElement('div');
            alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
            alertDiv.innerHTML = `
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            `;
            
            const container = document.querySelector('.container');
            if (container) {
                container.insertBefore(alertDiv, container.firstChild);
                
                // Auto-dismiss after 5 seconds
                setTimeout(() => {
                    if (alertDiv.parentNode) {
                        alertDiv.remove();
                    }
                }, 5000);
            }
        }
    },
    
    // Phone validation functionality
    validation: {
        // Real-time phone number validation
        validatePhoneInput: function(inputElement, feedbackElement) {
            const phoneNumber = inputElement.value.trim();
            
            if (!phoneNumber) {
                feedbackElement.innerHTML = '';
                return;
            }
            
            // Basic validation
            const errors = [];
            const suggestions = [];
            
            if (phoneNumber.length < 7) {
                errors.push('Phone number too short');
            }
            
            if (phoneNumber.length > 15) {
                errors.push('Phone number too long');
            }
            
            // Check for invalid characters
            const validChars = /^[\+\d\s\-\(\)]+$/;
            if (!validChars.test(phoneNumber)) {
                errors.push('Contains invalid characters');
                suggestions.push('Use only numbers, +, -, (, ), and spaces');
            }
            
            // Check for country code
            if (!phoneNumber.startsWith('+') && !phoneNumber.startsWith('00')) {
                suggestions.push('Consider adding country code for better accuracy');
            }
            
            // Display feedback
            let feedbackHTML = '';
            
            if (errors.length > 0) {
                feedbackHTML += errors.map(error => 
                    `<div class="text-danger"><i class="fas fa-exclamation-triangle"></i> ${error}</div>`
                ).join('');
            }
            
            if (suggestions.length > 0) {
                feedbackHTML += suggestions.map(suggestion => 
                    `<div class="text-info"><i class="fas fa-info-circle"></i> ${suggestion}</div>`
                ).join('');
            }
            
            if (errors.length === 0 && phoneNumber.startsWith('+')) {
                feedbackHTML += '<div class="text-success"><i class="fas fa-check"></i> International format detected</div>';
            }
            
            feedbackElement.innerHTML = feedbackHTML;
        },
        
        // Initialize validation for phone inputs
        initPhoneValidation: function() {
            const phoneInputs = document.querySelectorAll('input[type="tel"], input[name="phone_number"]');
            
            phoneInputs.forEach(input => {
                const feedbackElement = input.parentElement.querySelector('.validation-feedback') || 
                                      input.parentElement.nextElementSibling;
                
                if (feedbackElement) {
                    const debouncedValidation = PhoneInfoga.utils.debounce(() => {
                        PhoneInfoga.validation.validatePhoneInput(input, feedbackElement);
                    }, PhoneInfoga.config.debounceDelay);
                    
                    input.addEventListener('input', debouncedValidation);
                }
            });
        }
    },
    
    // Batch analysis functionality
    batch: {
        // Update batch statistics
        updateBatchStats: function(textareaElement, countElement, progressElement) {
            const lines = textareaElement.value.trim().split('\n').filter(line => line.trim() !== '');
            const count = lines.length;
            
            countElement.textContent = count;
            
            const percentage = Math.min((count / PhoneInfoga.config.maxBatchSize) * 100, 100);
            progressElement.style.width = percentage + '%';
            
            // Update progress bar color based on count
            progressElement.classList.remove('bg-primary', 'bg-warning', 'bg-danger');
            
            if (count > PhoneInfoga.config.maxBatchSize) {
                progressElement.classList.add('bg-danger');
                return 'error';
            } else if (count > 80) {
                progressElement.classList.add('bg-warning');
                return 'warning';
            } else {
                progressElement.classList.add('bg-primary');
                return 'success';
            }
        },
        
        // Validate batch input
        validateBatchInput: function(textareaElement) {
            const lines = textareaElement.value.trim().split('\n');
            const validNumbers = [];
            const invalidNumbers = [];
            
            lines.forEach((line, index) => {
                const trimmed = line.trim();
                if (trimmed) {
                    if (PhoneInfoga.utils.isValidPhoneFormat(trimmed)) {
                        validNumbers.push({ line: index + 1, number: trimmed });
                    } else {
                        invalidNumbers.push({ line: index + 1, number: trimmed });
                    }
                }
            });
            
            return { validNumbers, invalidNumbers };
        },
        
        // Initialize batch functionality
        initBatchAnalysis: function() {
            const textarea = document.getElementById('phone_numbers');
            const countElement = document.getElementById('numberCount');
            const progressElement = document.getElementById('numberProgress');
            const submitButton = document.getElementById('batchAnalyzeBtn');
            
            if (textarea && countElement && progressElement) {
                const updateStats = () => {
                    const status = PhoneInfoga.batch.updateBatchStats(textarea, countElement, progressElement);
                    
                    if (submitButton) {
                        submitButton.disabled = (status === 'error' || textarea.value.trim() === '');
                    }
                };
                
                textarea.addEventListener('input', PhoneInfoga.utils.debounce(updateStats, 300));
                updateStats(); // Initial update
            }
        }
    },
    
    // Export functionality
    export: {
        // Export analysis results as JSON
        exportAsJSON: function(data, filename) {
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(data, null, 2));
            const downloadAnchorNode = document.createElement('a');
            downloadAnchorNode.setAttribute("href", dataStr);
            downloadAnchorNode.setAttribute("download", filename);
            document.body.appendChild(downloadAnchorNode);
            downloadAnchorNode.click();
            downloadAnchorNode.remove();
        },
        
        // Export analysis results as CSV
        exportAsCSV: function(data, filename) {
            const csvContent = PhoneInfoga.export.convertToCSV(data);
            const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
            const link = document.createElement("a");
            
            if (link.download !== undefined) {
                const url = URL.createObjectURL(blob);
                link.setAttribute("href", url);
                link.setAttribute("download", filename);
                link.style.visibility = 'hidden';
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
            }
        },
        
        // Convert data to CSV format
        convertToCSV: function(data) {
            if (!Array.isArray(data)) {
                data = [data];
            }
            
            const headers = ['Phone Number', 'Formatted', 'Country', 'Carrier', 'Line Type', 'Valid', 'Analysis Date'];
            const csvRows = [headers.join(',')];
            
            data.forEach(item => {
                const row = [
                    item.phone_number || '',
                    item.formatted_number || '',
                    item.country_name || '',
                    item.carrier || '',
                    item.line_type || '',
                    item.is_valid ? 'Yes' : 'No',
                    item.created_at || new Date().toISOString()
                ];
                csvRows.push(row.map(field => `"${field}"`).join(','));
            });
            
            return csvRows.join('\n');
        }
    },
    
    // Animation utilities
    animations: {
        // Fade in element
        fadeIn: function(element, duration = 500) {
            element.style.opacity = '0';
            element.style.display = 'block';
            
            let start = null;
            function animate(timestamp) {
                if (!start) start = timestamp;
                const progress = timestamp - start;
                
                element.style.opacity = Math.min(progress / duration, 1);
                
                if (progress < duration) {
                    requestAnimationFrame(animate);
                }
            }
            
            requestAnimationFrame(animate);
        },
        
        // Add fade-in class to elements
        addFadeIn: function(selector) {
            const elements = document.querySelectorAll(selector);
            elements.forEach(el => el.classList.add('fade-in'));
        }
    },
    
    // Initialize all functionality
    init: function() {
        // Initialize validation
        PhoneInfoga.validation.initPhoneValidation();
        
        // Initialize batch analysis
        PhoneInfoga.batch.initBatchAnalysis();
        
        // Add fade-in animations to cards
        PhoneInfoga.animations.addFadeIn('.card');
        
        // Initialize tooltips
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
        
        console.log('PhoneInfoga initialized successfully');
    }
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    PhoneInfoga.init();
});

// Global functions for template usage
function fillExample(phoneNumber) {
    const input = document.getElementById('phone_number');
    if (input) {
        input.value = phoneNumber;
        input.dispatchEvent(new Event('input'));
    }
}

function clearForm() {
    const input = document.getElementById('phone_number');
    const feedback = document.getElementById('validation-feedback');
    
    if (input) input.value = '';
    if (feedback) feedback.innerHTML = '';
}

function loadExample() {
    const textarea = document.getElementById('phone_numbers');
    const batchName = document.getElementById('batch_name');
    
    if (textarea) {
        const exampleNumbers = `+1 555-123-4567
+44 20 7946 0958
+33 1 42 68 53 00
+49 30 12345678
+81 3-1234-5678
+61 2 9876 5432`;
        
        textarea.value = exampleNumbers;
        textarea.dispatchEvent(new Event('input'));
    }
    
    if (batchName) {
        batchName.value = 'Example International Numbers';
    }
}

function clearBatch() {
    const textarea = document.getElementById('phone_numbers');
    const batchName = document.getElementById('batch_name');
    
    if (textarea) {
        textarea.value = '';
        textarea.dispatchEvent(new Event('input'));
    }
    
    if (batchName) {
        batchName.value = '';
    }
}

function exportResults() {
    // This function is called from templates
    // Implementation depends on the specific results data available
    PhoneInfoga.utils.showNotification('Export functionality triggered', 'info');
}
