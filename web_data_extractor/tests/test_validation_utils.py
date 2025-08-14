# web_data_extractor/tests/test_validation_utils.py

import unittest
from utils.validation import ( # FIX: Absolute import
    validate_menu_choice,
    validate_template_choice,
    validate_export_format,
    validate_template_name,
    validate_load_option
)

class TestValidationUtils(unittest.TestCase):

    def test_validate_menu_choice(self):
        self.assertTrue(validate_menu_choice('1'))
        self.assertTrue(validate_menu_choice('6'))
        self.assertFalse(validate_menu_choice('0'))
        self.assertFalse(validate_menu_choice('7'))
        self.assertFalse(validate_menu_choice('abc'))
        self.assertFalse(validate_menu_choice(''))

    def test_validate_template_choice(self):
        self.assertTrue(validate_template_choice('back', 5))
        self.assertTrue(validate_template_choice('1', 5))
        self.assertTrue(validate_template_choice('5', 5))
        self.assertFalse(validate_template_choice('0', 5))
        self.assertFalse(validate_template_choice('6', 5))
        self.assertFalse(validate_template_choice('xyz', 5))

    def test_validate_export_format(self):
        self.assertTrue(validate_export_format('csv'))
        self.assertTrue(validate_export_format('JSON')) # Case insensitive
        self.assertFalse(validate_export_format('txt'))
        self.assertFalse(validate_export_format(''))

    def test_validate_template_name(self):
        existing_templates = ['template_a', 'template_b']
        self.assertTrue(validate_template_name('template_a', existing_templates))
        self.assertFalse(validate_template_name('template_c', existing_templates))
        self.assertFalse(validate_template_name('', existing_templates))

    def test_validate_load_option(self):
        self.assertTrue(validate_load_option('1'))
        self.assertFalse(validate_load_option('2'))
        self.assertFalse(validate_load_option('abc'))
        self.assertFalse(validate_load_option(''))

if __name__ == '__main__':
    unittest.main()