# web_data_extractor/data_handlers/reporter.py

import logging
from data_handlers.validator import DataValidator

class StatsReporter:
    """Generates reports on extracted data quality"""

    @staticmethod
    def report(records, template):
        """Print extraction statistics and validation results"""
        if not records:
            print("There are no records to report on")
            return

        validator = DataValidator()
        error_count = 0
        field_errors = {}
        regex_validation_errors = 0 # Renamed for clarity to distinguish from re.error

        for record in records:
            errors = validator.validate(record, template)
            if errors:
                error_count += 1
                for field, msg in errors.items():
                    field_errors[field] = field_errors.get(field, 0) + 1
                    if 'pattern mismatch' in msg.lower():
                        regex_validation_errors += 1

        print("\nExtraction Report")
        print("=================")
        print(f"Total records extracted: {len(records)}")
        print(f"Records with validation issues: {error_count} ({error_count/len(records):.1%})")

        if regex_validation_errors > 0:
            print(f"Records with regex pattern mismatches (validation): {regex_validation_errors}")

        if field_errors:
            print("\nField-level Issues:")
            for field, count in field_errors.items():
                print(f"- {field}: {count} issues")

