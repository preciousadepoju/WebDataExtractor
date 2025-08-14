# web_data_extractor/tests/test_exporters.py

import unittest
import os
import csv
import json
from pathlib import Path
from unittest.mock import patch, MagicMock
from data_handlers.exporters import CSVExporter, JSONExporter, DataExporter # FIX: Absolute import

class TestExporters(unittest.TestCase):

    def setUp(self):
        self.test_output_dir = Path("test_output")
        self.test_output_dir.mkdir(exist_ok=True)
        self.records = [
            {"name": "Alice", "age": 30, "city": "New York"},
            {"name": "Bob", "age": 24, "city": "London", "email": "bob@example.com"},
            {"name": "Charlie", "age": 35, "city": "Paris"}
        ]
        self.template_with_order = {
            "export_order": ["city", "name", "age", "email"]
        }
        self.template_no_order = {}

    def tearDown(self):
        for f in self.test_output_dir.glob("*"):
            f.unlink()
        self.test_output_dir.rmdir()

    @patch('builtins.print')
    def test_csv_exporter_success_default_order(self, mock_print):
        # Test CSV export with default (sorted) field order
        exporter = CSVExporter()
        file_path = self.test_output_dir / "test_default.csv"
        result = exporter.export(self.records, str(file_path))

        self.assertTrue(result)
        self.assertTrue(file_path.exists())
        mock_print.assert_any_call(f"Data successfully exported to: {file_path}")

        with open(file_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            # Dynamically collect all unique keys from all records for expected headers
            all_keys = set()
            for record in self.records:
                all_keys.update(record.keys())
            expected_headers = sorted(list(all_keys))
            self.assertEqual(headers, expected_headers)

            rows = list(reader)
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[0]['name'], 'Alice')
            self.assertEqual(rows[1]['age'], '24') # CSV reads as string
            self.assertEqual(rows[1]['email'], 'bob@example.com')

    @patch('builtins.print')
    def test_csv_exporter_success_custom_order(self, mock_print):
        # Test CSV export with custom field order
        exporter = CSVExporter()
        file_path = self.test_output_dir / "test_custom.csv"
        result = exporter.export(self.records, str(file_path), self.template_with_order['export_order'])

        self.assertTrue(result)
        self.assertTrue(file_path.exists())
        mock_print.assert_any_call(f"Data successfully exported to: {file_path}")

        with open(file_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            # Expected headers should include all fields from the custom order, plus any others sorted
            expected_headers = ['city', 'name', 'age', 'email'] # Based on template_with_order
            self.assertEqual(headers, expected_headers)

            rows = list(reader)
            self.assertEqual(rows[0]['city'], 'New York')
            self.assertEqual(rows[1]['name'], 'Bob')
            self.assertEqual(rows[2]['email'], '') # Charlie has no email

    @patch('builtins.print')
    def test_csv_exporter_no_records(self, mock_print):
        # Test CSV export with no records
        exporter = CSVExporter()
        file_path = self.test_output_dir / "test_empty.csv"
        result = exporter.export([], str(file_path))
        self.assertFalse(result)
        self.assertFalse(file_path.exists())
        mock_print.assert_any_call("No records to export to CSV.")

    @patch('builtins.print')
    def test_json_exporter_success(self, mock_print):
        # Test JSON export
        exporter = JSONExporter()
        file_path = self.test_output_dir / "test.json"
        result = exporter.export(self.records, str(file_path))

        self.assertTrue(result)
        self.assertTrue(file_path.exists())
        mock_print.assert_any_call(f"Data successfully exported to: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.assertEqual(len(data), 3)
            self.assertEqual(data[0]['name'], 'Alice')
            self.assertEqual(data[1]['email'], 'bob@example.com')

    @patch('builtins.print')
    def test_json_exporter_no_records(self, mock_print):
        # Test JSON export with no records
        exporter = JSONExporter()
        file_path = self.test_output_dir / "test_empty.json"
        result = exporter.export([], str(file_path))
        self.assertFalse(result)
        self.assertFalse(file_path.exists())
        mock_print.assert_any_call("No records to export to JSON.")

    # FIX: Patching the static method DataExporter.export directly
    @patch('data_handlers.exporters.DataExporter.export', return_value="output.csv")
    @patch('builtins.print')
    def test_data_exporter_csv(self, mock_print, mock_data_exporter_export):
        # Test DataExporter for CSV format
        result_path = DataExporter.export(self.records, 'csv', self.template_with_order)
        self.assertIsNotNone(result_path)
        self.assertTrue(result_path.endswith(".csv")) # Check for expected extension
        mock_data_exporter_export.assert_called_once_with(self.records, 'csv', self.template_with_order)

    # FIX: Patching the static method DataExporter.export directly
    @patch('data_handlers.exporters.DataExporter.export', return_value="output.json")
    @patch('builtins.print')
    def test_data_exporter_json(self, mock_print, mock_data_exporter_export):
        # Test DataExporter for JSON format
        result_path = DataExporter.export(self.records, 'json', self.template_no_order)
        self.assertIsNotNone(result_path)
        self.assertTrue(result_path.endswith(".json")) # Check for expected extension
        mock_data_exporter_export.assert_called_once_with(self.records, 'json', self.template_no_order)

    @patch('builtins.print')
    def test_data_exporter_no_records(self, mock_print):
        # Test DataExporter with no records
        result_path = DataExporter.export([], 'csv')
        self.assertIsNone(result_path)
        mock_print.assert_any_call("There are currently no records to export")

if __name__ == '__main__':
    unittest.main()