# web_data_extractor/data_handlers/exporters.py

import json
import csv
import logging
from datetime import datetime

class BaseExporter:
    """Base class for data exporters"""
    def export(self, records, file_path, field_order=None):
        raise NotImplementedError

class CSVExporter(BaseExporter):
    """Exports data to CSV format with controlled field order"""

    def export(self, records, file_path, field_order=None):
        """
        Export records to CSV file

        Args:
            records (list): List of dictionaries to export
            file_path (str): Destination file path
            field_order (list): Optional list specifying field order

        Returns:
            bool: True if export succeeded
        """
        if not records:
            print("No records to export to CSV.")
            return False

        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                if not records: # Redundant check, but harmless
                    return False

                if field_order:
                    # Start with fields explicitly in the export_order
                    fieldnames = [f for f in field_order]
                    # Collect all unique keys from all records
                    all_record_keys = set()
                    for record in records:
                        all_record_keys.update(record.keys())
                    # Add any keys from records that were not in the explicit field_order, sorted
                    fieldnames.extend(sorted([f for f in all_record_keys if f not in fieldnames]))
                else:
                    # Default: collect all unique keys from all records and sort them
                    all_keys = set()
                    for record in records:
                        all_keys.update(record.keys())
                    fieldnames = sorted(list(all_keys))

                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for record in records:
                    ordered_record = {}
                    for field in fieldnames:
                        value = record.get(field)
                        if isinstance(value, list):
                            ordered_record[field] = ' '.join(str(i) for i in value)
                        else:
                            ordered_record[field] = str(value) if value is not None else ''
                    writer.writerow(ordered_record)

            print(f"Data successfully exported to: {file_path}")
            return True
        except (IOError, OSError) as e:
            logging.error(f"CSV export failed due to file system error for '{file_path}': {e}", exc_info=True)
            print(f"Error: Failed to write CSV file to '{file_path}'. Please check permissions or disk space. Details: {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred during CSV export for '{file_path}': {e}", exc_info=True)
            print(f"An unexpected error occurred during CSV export. Details: {e}")
        return False

class JSONExporter(BaseExporter):
    """Exports data to JSON format"""

    def export(self, records, file_path, field_order=None):
        """
        Export records to JSON file

        Args:
            records (list): List of dictionaries to export
            file_path (str): Destination file path
            field_order (list): Optional (ignored for JSON)

        Returns:
            bool: True if export succeeded
        """
        if not records:
            print("No records to export to JSON.")
            return False

        try:
            processed = []
            for record in records:
                processed_record = {}
                for k, v in record.items():
                    if isinstance(v, list):
                        processed_record[k] = ' '.join(str(i) for i in v)
                    else:
                        processed_record[k] = v
                processed.append(processed_record)

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(processed, f, indent=2)

            print(f"Data successfully exported to: {file_path}")
            return True
        except (IOError, OSError) as e:
            logging.error(f"JSON export failed due to file system error for '{file_path}': {e}", exc_info=True)
            print(f"Error: Failed to write JSON file to '{file_path}'. Please check permissions or disk space. Details: {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred during JSON export for '{file_path}': {e}", exc_info=True)
            print(f"An unexpected error occurred during JSON export. Details: {e}")
        return False

class DataExporter:
    """Manages data export operations with template-aware ordering"""

    exporters = {
        'csv': CSVExporter(),
        'json': JSONExporter()
    }

    @staticmethod
    def export(records, file_format, template=None):
        """
        Export records in specified format with field ordering

        Args:
            records (list): Data to export
            file_format (str): Export format ('csv' or 'json')
            template (dict): Optional template for field ordering

        Returns:
            str: Path to exported file or None if failed
        """
        if not records:
            print("There are currently no records to export")
            return None

        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"output_{ts}.{file_format}"
        exporter = DataExporter.exporters.get(file_format)

        field_order = template.get('export_order') if template else None

        # The exporter.export method now handles its own success/failure message printing
        if exporter and exporter.export(records, filename, field_order):
            return filename
        return None