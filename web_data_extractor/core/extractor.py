# web_data_extractor/core/extractor.py

import re
from html.parser import HTMLParser
import logging

class HTMLDataExtractor(HTMLParser):
    """Extracts structured data from HTML using template definitions"""

    def __init__(self):
        super().__init__()
        self.template = None
        self.records = []
        self.current_record = None
        self.tag_stack = []
        self.container_stack = []
        self.field_context = [] # Stores field names that are currently active for data capture

    def handle_starttag(self, tag, attrs):
        """Handle HTML start tags and match against template"""
        attrs_dict = dict(attrs)
        self.tag_stack.append((tag, attrs_dict))

        if self.template and 'record_container' in self.template:
            rc = self.template['record_container']
            if (tag == rc['tag'] and
                all(attrs_dict.get(k) == v for k, v in rc.get('attributes', {}).items())):
                # Found a record container
                self.container_stack.append(len(self.records)) # Mark the start of a new record
                self.current_record = {}
                # Initialize all fields for the current record to empty lists
                for field in self.template.get('fields', []):
                    self.current_record[field['name']] = []

        # If we are inside a record, check for field selectors
        if self.current_record is not None:
            for field in self.template.get('fields', []):
                selector = field.get('selector', {})
                if (tag == selector.get('tag') and
                    all(attrs_dict.get(k) == v for k, v in selector.get('attributes', {}).items())):
                    # Found a field. Add its name to the field_context stack.
                    # We store the field name to know which field's data to capture in handle_data
                    self.field_context.append(field['name'])

    def handle_endtag(self, tag):
        """Handle HTML end tags and complete records/fields"""
        if not self.tag_stack:
            return

        # Pop from tag_stack first to ensure it's always in sync
        popped_tag, _ = self.tag_stack.pop()

        # Check if the closing tag matches the current record container
        if (self.template and 'record_container' in self.template and
            tag == self.template['record_container']['tag'] and
            self.container_stack):

            # Only finalize record if this is the outermost container for the current record
            if len(self.container_stack) == 1 and self.current_record:
                # Clean up the record: if a field has only one value, store it directly, else keep as list
                clean_record = {}
                for k, v in self.current_record.items():
                    if isinstance(v, list):
                        clean_record[k] = ' '.join(v).strip() # Join list into a single string
                    else:
                        clean_record[k] = v
                self.records.append(clean_record)

            # Pop from container_stack
            if self.container_stack:
                self.container_stack.pop()
                # If container stack is empty after pop, it means we've exited the main record, so reset current_record
                if not self.container_stack:
                    self.current_record = None

        # Check if the closing tag matches a field's selector tag that is currently active in field_context
        if self.field_context:
            # Get the name of the field currently at the top of the field_context stack
            current_field_name_on_stack = self.field_context[-1]
            # Find the full field definition from the template using its name
            field_def = next(
                (f for f in self.template['fields'] if f['name'] == current_field_name_on_stack),
                None
            )
            # If the current closing tag matches the selector tag of this active field, pop it from context
            if field_def and tag == field_def['selector']['tag']:
                self.field_context.pop()

    def handle_data(self, data):
        """Capture text data for active fields"""
        # Only process data if we are inside a record AND a field context is active
        if not self.current_record or not self.field_context:
            return

        text = data.strip()
        if not text:
            return

        # Get the name of the most recently opened field
        active_field_name = self.field_context[-1]
        field_def = next(
            (f for f in self.template['fields'] if f['name'] == active_field_name),
            None
        )

        if field_def:
            if 'regex' in field_def:
                try:
                    match = re.search(field_def['regex'], text)
                    if match:
                        # If a capturing group exists, use group(1), otherwise use the whole match
                        extracted = match.group(1) if len(match.groups()) >= 1 else match.group(0)
                        self._add_field_data(active_field_name, extracted)
                        return # Data handled by regex, skip general add
                except re.error:
                    # This implies a bad regex in the template, which should ideally be caught during template creation/modification
                    logging.error(f"Regex error during data handling for field '{active_field_name}' with regex '{field_def['regex']}' on text '{text[:50]}...'", exc_info=True)
                    # If regex fails, fall through to adding raw text
                    pass

            # Add the raw text if no regex or regex didn't match/failed
            self._add_field_data(active_field_name, text)

    def _add_field_data(self, field_name, value):
        """Helper method for consistent data storage"""
        if field_name in self.current_record:
            self.current_record[field_name].append(value)
        else:
            self.current_record[field_name] = [value]