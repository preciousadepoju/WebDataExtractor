# web_data_extractor/tests/test_template_manager.py

import unittest
import json
import os
from pathlib import Path
from unittest.mock import patch, mock_open
from templates.manager import TemplateManager
from templates.builtin import BuiltInTemplates

class TestTemplateManager(unittest.TestCase):

    def setUp(self):
        # Create a temporary directory for templates for testing
        self.test_templates_dir = Path("test_templates_dir")
        self.test_templates_dir.mkdir(exist_ok=True)
        self.manager = TemplateManager()
        self.manager.templates_dir = self.test_templates_dir # Override with test directory

        # Clean up any existing test templates
        for f in self.test_templates_dir.glob("*.json"):
            f.unlink()

    def tearDown(self):
        # Clean up the temporary directory after tests
        for f in self.test_templates_dir.glob("*.json"):
            f.unlink()
        self.test_templates_dir.rmdir()

    def test_list_templates_empty(self):
        # Test listing templates when no custom templates exist
        self.assertEqual(self.manager.list_templates(), [])

    def test_list_templates_with_custom(self):
        # Test listing templates with custom templates present
        (self.test_templates_dir / "test_template1.json").write_text("{}")
        (self.test_templates_dir / "test_template2.json").write_text("{}")
        templates = self.manager.list_templates()
        self.assertIn("test_template1", templates)
        self.assertIn("test_template2", templates)
        self.assertEqual(len(templates), 2)

    def test_load_template_custom_success(self):
        # Test loading a custom template successfully
        test_data = {"key": "value"}
        (self.test_templates_dir / "custom_test.json").write_text(json.dumps(test_data))
        loaded_template = self.manager.load_template("custom_test")
        self.assertEqual(loaded_template, test_data)

    def test_load_template_builtin_success(self):
        # Test loading a built-in template
        builtin_name = BuiltInTemplates.list_templates()[0]
        loaded_template = self.manager.load_template(builtin_name)
        self.assertIsNotNone(loaded_template)
        self.assertEqual(loaded_template, BuiltInTemplates.get_template(builtin_name))

    def test_load_template_not_found(self):
        # Test loading a non-existent template
        with patch('builtins.print') as mock_print:
            loaded_template = self.manager.load_template("non_existent")
            self.assertIsNone(loaded_template)
            mock_print.assert_any_call("Error: Template 'non_existent' not found. Please ensure the file exists.")

    @patch('builtins.input', side_effect=[
        'new_template',
        'div',
        '',
        'field1',
        'span',
        '',
        'text',
        'no',
        '',
        '',
        'no'
    ])
    @patch('builtins.print')
    def test_create_template_success(self, mock_print, mock_input):
        # Test successful creation of a new template
        self.manager.create_template()
        self.assertTrue((self.test_templates_dir / "new_template.json").exists())
        with open(self.test_templates_dir / "new_template.json", "r") as f:
            template_data = json.load(f)
            self.assertEqual(template_data['record_container']['tag'], 'div')
            self.assertEqual(template_data['fields'][0]['name'], 'field1')
        mock_print.assert_any_call("\nTemplate 'new_template' saved successfully.")

    @patch('builtins.input', side_effect=['existing_template', 'no', 'q'])
    @patch('builtins.print')
    def test_create_template_cancel_overwrite(self, mock_print, mock_input):
        # Test cancelling overwrite of an existing template
        (self.test_templates_dir / "existing_template.json").write_text("{}")
        self.manager.create_template()
        mock_print.assert_any_call("Template creation cancelled.")

    @patch('templates.builtin.BuiltInTemplates.list_templates', return_value=['e-commerce_template', 'contact_template'])
    @patch('builtins.print')
    def test_delete_template_builtin(self, mock_print, mock_list_templates):
        # Test attempting to delete a built-in template
        builtin_name = 'e-commerce_template'
        result = self.manager.delete_template(builtin_name)
        self.assertFalse(result)
        expected_message = f"Error: Cannot delete built-in template '{builtin_name}'."
        mock_print.assert_any_call(expected_message)

    @patch('builtins.print')
    def test_delete_template_not_found(self, mock_print):
        # Test attempting to delete a non-existent template
        result = self.manager.delete_template("non_existent_template")
        self.assertFalse(result)
        mock_print.assert_any_call("Error: Template 'non_existent_template' does not exist.")

    @patch('builtins.input', side_effect=['new_div', 'new_class', 'new_name', 'new_tag', 'new_field_class', 'number', 'yes', r'\d+', ''])
    @patch('builtins.print')
    def test_modify_template_success(self, mock_print, mock_input):
        # Test successful modification of a custom template
        initial_template = {
            "record_container": {"tag": "old_div", "attributes": {"class": "old_class"}},
            "fields": [
                {"name": "old_field_name", "selector": {"tag": "old_tag", "attributes": {"class": "old_field_class"}}, "type": "text", "regex": r'old_regex'}
            ],
            "export_order": ["old_field_name"]
        }
        (self.test_templates_dir / "modify_me.json").write_text(json.dumps(initial_template))

        self.manager.modify_template("modify_me")

        with open(self.test_templates_dir / "modify_me.json", "r") as f:
            modified_template = json.load(f)

        self.assertEqual(modified_template['record_container']['tag'], 'new_div')
        self.assertEqual(modified_template['record_container']['attributes']['class'], 'new_class')
        self.assertEqual(modified_template['fields'][0]['name'], 'new_name')
        self.assertEqual(modified_template['fields'][0]['selector']['tag'], 'new_tag')
        self.assertEqual(modified_template['fields'][0]['selector']['attributes']['class'], 'new_field_class')
        self.assertEqual(modified_template['fields'][0]['type'], 'number')
        self.assertEqual(modified_template['fields'][0]['regex'], r'\d+')
        mock_print.assert_any_call("\nTemplate 'modify_me' updated successfully.")

    @patch('builtins.print')
    def test_modify_template_builtin(self, mock_print):
        # Test attempting to modify a built-in template
        builtin_name = BuiltInTemplates.list_templates()[0]
        self.manager.modify_template(builtin_name)
        mock_print.assert_any_call(f"Error: Built-in template '{builtin_name}' cannot be modified.")

if __name__ == '__main__':
    unittest.main()