# web_data_extractor/tests/test_validator.py

import unittest
import re
from data_handlers.validator import DataValidator # FIX: Absolute import

class TestDataValidator(unittest.TestCase):

    def setUp(self):
        self.validator = DataValidator()

    def test_valid_record(self):
        # Test a record that completely matches the template
        template = {
            "fields": [
                {"name": "title", "type": "text"},
                {"name": "price", "type": "number", "regex": r"(\d+\.\d{2})"}, # Updated regex to match number only
                {"name": "description", "type": "text"}
            ]
        }
        record = {
            "title": "Test Product",
            "price": "12.34", # Changed to string without '$'
            "description": "A valid description."
        }
        errors = self.validator.validate(record, template)
        self.assertEqual(errors, {})

    def test_missing_required_field(self):
        # Test a record missing a required field
        template = {
            "fields": [
                {"name": "title", "type": "text", "required": True},
                {"name": "price", "type": "number"}
            ]
        }
        record = {
            "price": "50.00"
        }
        errors = self.validator.validate(record, template)
        self.assertIn('title', errors)
        self.assertEqual(errors['title'], 'Missing required field')

    def test_invalid_number_format(self):
        # Test a field with an invalid number format
        template = {
            "fields": [
                {"name": "price", "type": "number"}
            ]
        }
        record = {
            "price": "not_a_number"
        }
        errors = self.validator.validate(record, template)
        self.assertIn('price', errors)
        self.assertEqual(errors['price'], 'Invalid number format')

    def test_regex_pattern_mismatch(self):
        # Test a field where data doesn't match the regex
        template = {
            "fields": [
                {"name": "email", "type": "text", "regex": r"([\w\.-]+@[\w\.-]+)"} # Updated regex
            ]
        }
        record = {
            "email": "invalid-email"
        }
        errors = self.validator.validate(record, template)
        self.assertIn('email', errors)
        self.assertEqual(errors['email'], 'Pattern mismatch')

    def test_regex_pattern_match(self):
        # Test a field where data matches the regex
        template = {
            "fields": [
                {"name": "email", "type": "text", "regex": r"([\w\.-]+@[\w\.-]+)"} # Updated regex
            ]
        }
        record = {
            "email": "test@example.com"
        }
        errors = self.validator.validate(record, template)
        self.assertEqual(errors, {})

    def test_empty_value_not_required(self):
        # Test an empty field that is not required
        template = {
            "fields": [
                {"name": "optional_field", "type": "text"}
            ]
        }
        record = {
            "optional_field": ""
        }
        errors = self.validator.validate(record, template)
        self.assertEqual(errors, {})

    def test_list_value_conversion(self):
        # Test that list values are correctly converted to string for validation
        template = {
            "fields": [
                {"name": "content", "type": "text", "regex": r"Hello World"}
            ]
        }
        record = {
            "content": ["Hello", "World"]
        }
        errors = self.validator.validate(record, template)
        self.assertEqual(errors, {})

        record_no_match = {
            "content": ["Goodbye", "World"]
        }
        errors_no_match = self.validator.validate(record_no_match, template)
        self.assertIn('content', errors_no_match)
        self.assertEqual(errors_no_match['content'], 'Pattern mismatch')

if __name__ == '__main__':
    unittest.main()