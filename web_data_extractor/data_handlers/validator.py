# web_data_extractor/data_handlers/validator.py

import re
import logging

class DataValidator:
    """Validates extracted data against template specifications"""

    def validate(self, record, template):
        """
        Validate a record against its template

        Args:
            record (dict): Extracted data record
            template (dict): Template definition

        Returns:
            dict: Field names mapped to error messages (empty if valid)
        """
        errors = {}
        for field in template.get('fields', []):
            name = field['name']
            value = record.get(name, '')

            if isinstance(value, list):
                value = ' '.join(str(v) for v in value if v).strip()

            if not value:
                if field.get('required', False):
                    errors[name] = 'Missing required field'
                continue

            if field.get('type') == 'number':
                try:
                    float(value)
                except ValueError:
                    errors[name] = 'Invalid number format'

            if 'regex' in field and value:
                try:
                    if not re.search(field['regex'], str(value)):
                        errors[name] = 'Pattern mismatch'
                except re.error:
                    errors[name] = 'Invalid regex pattern' # This error indicates a bad regex in template, not data
                    logging.error(f"Invalid regex pattern in template for field '{name}': {field['regex']}", exc_info=True)

        return errors