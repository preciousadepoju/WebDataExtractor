# web_data_extractor/tests/test_builtin_templates.py

import unittest
from templates.builtin import BuiltInTemplates # FIX: Absolute import

class TestBuiltInTemplates(unittest.TestCase):

    def test_list_templates(self):
        # Test that list_templates returns a list of expected names
        template_names = BuiltInTemplates.list_templates()
        self.assertIsInstance(template_names, list)
        self.assertGreater(len(template_names), 0) # Ensure there's at least one template
        self.assertIn('e-commerce_template', template_names)
        self.assertIn('contact_template', template_names)
        self.assertIn('news_template', template_names)
        self.assertIn('book_catalog_template', template_names)

    def test_get_template_existing(self):
        # Test retrieving an existing built-in template
        ecommerce_template = BuiltInTemplates.get_template('e-commerce_template')
        self.assertIsNotNone(ecommerce_template)
        self.assertIsInstance(ecommerce_template, dict)
        self.assertIn('description', ecommerce_template)
        self.assertIn('record_container', ecommerce_template)
        self.assertIn('fields', ecommerce_template)
        self.assertIn('export_order', ecommerce_template)
        self.assertEqual(ecommerce_template['description'], "For e-commerce product listings")

    def test_get_template_non_existent(self):
        # Test retrieving a non-existent built-in template
        non_existent_template = BuiltInTemplates.get_template('non_existent_template')
        self.assertIsNone(non_existent_template)

    def test_template_structure(self):
        # Test the general structure of all built-in templates
        for name in BuiltInTemplates.list_templates():
            template = BuiltInTemplates.get_template(name)
            self.assertIsNotNone(template, f"Template '{name}' should not be None")
            self.assertIsInstance(template, dict, f"Template '{name}' should be a dictionary")
            self.assertIn('description', template, f"Template '{name}' missing 'description'")
            self.assertIn('record_container', template, f"Template '{name}' missing 'record_container'")
            self.assertIn('fields', template, f"Template '{name}' missing 'fields'")
            self.assertIsInstance(template['record_container'], dict, f"Template '{name}' record_container not dict")
            self.assertIsInstance(template['fields'], list, f"Template '{name}' fields not list")

            for field in template['fields']:
                self.assertIsInstance(field, dict, f"Field in '{name}' not a dictionary")
                self.assertIn('name', field, f"Field in '{name}' missing 'name'")
                self.assertIn('selector', field, f"Field in '{name}' missing 'selector'")
                self.assertIsInstance(field['selector'], dict, f"Field selector in '{name}' not dict")
                self.assertIn('tag', field['selector'], f"Field selector in '{name}' missing 'tag'")
                self.assertIn('attributes', field['selector'], f"Field selector in '{name}' missing 'attributes'")
                self.assertIsInstance(field['selector']['attributes'], dict, f"Field selector attributes in '{name}' not dict")

            if 'export_order' in template:
                self.assertIsInstance(template['export_order'], list, f"Template '{name}' export_order not list")
                # Ensure all fields in export_order actually exist in fields
                field_names = {f['name'] for f in template['fields']}
                for export_field in template['export_order']:
                    self.assertIn(export_field, field_names, f"Export field '{export_field}' in '{name}' not found in defined fields.")

if __name__ == '__main__':
    unittest.main()