# web_data_extractor/templates/manager.py

import json
import re
import logging
from pathlib import Path

from templates.builtin import BuiltInTemplates

class TemplateManager:
    """Handles creation, storage, retrieval, and deletion of extraction templates"""

    def __init__(self):
        """Initialize template storage directory"""
        self.templates_dir = Path("templates")
        self.templates_dir.mkdir(exist_ok=True)

    def list_templates(self):
        """List all available user-created templates"""
        return [p.stem for p in self.templates_dir.glob("*.json")]

    def load_template(self, name):
        """
        Load a template from disk

        Args:
            name (str): Name of template to load (without .json extension)

        Returns:
            dict: Loaded template data or None if loading fails
        """
        # Built-in templates don't need file operations error handling
        if name in BuiltInTemplates.list_templates():
            return BuiltInTemplates.get_template(name)

        template_path = self.templates_dir / f"{name}.json"
        try:
            with open(template_path, "r", encoding="utf-8") as f:
                template_data = json.load(f)
            print(f"Template '{name}' loaded successfully.")
            return template_data
        except FileNotFoundError:
            logging.error(f"Template '{name}.json' not found at {template_path}", exc_info=True)
            print(f"Error: Template '{name}' not found. Please ensure the file exists.")
        except json.JSONDecodeError as e:
            logging.error(f"Template '{name}.json' is malformed JSON: {e}", exc_info=True)
            print(f"Error: Template '{name}' is corrupted or not a valid JSON file. Details: {e}")
        except (IOError, OSError) as e:
            logging.error(f"An I/O error occurred loading template '{name}': {e}", exc_info=True)
            print(f"An I/O error occurred while loading template '{name}': {e}")
        except Exception as e: # Catch any other unexpected errors during file access
            logging.error(f"An unexpected error occurred loading template '{name}': {e}", exc_info=True)
            print(f"An unexpected error occurred while loading template '{name}': {e}")
        return None

    def create_template(self):
        """Interactive template creation wizard (now with proper loop control)"""
        while True:  # Main template creation loop
            print("\n--- Template Creation Wizard ---")
            name = input("Enter a name for your new template (or 'q' to quit): ").strip()

            if name.lower() == 'q':  # Exit point for quitting template creation
                print("Returning to template management menu.")
                return

            # Check for existing template
            template_file_path = self.templates_dir / f"{name}.json"
            if template_file_path.exists():
                overwrite = input(f"Template '{name}' already exists. Do you wish to Overwrite? (yes/no): ").lower()
                if overwrite != 'yes':
                    print("Template creation cancelled.")
                    continue  # Skip to next iteration to create a different template

            print("\n--- Record Container Settings ---")
            tag = input("Enter tag name for each record container (e.g., div): ").strip()
            cls = input("Enter class for the container (optional): ").strip()
            container = {"tag": tag, "attributes": {}}
            if cls:
                container["attributes"]["class"] = cls

            fields = []
            print("\n--- Field Definitions ---")
            while True:  # Field definition loop
                print("\nAdd a new field (leave blank to finish adding fields)")
                field_name = input("Field name: ").strip()

                if not field_name:  # Exit point for finishing fields
                    if not fields:
                        print("Error: At least one field is required!")
                        continue
                    break

                # Field details collection
                field_tag = input("   Tag to match: ").strip()
                field_cls = input("   Class (optional): ").strip()
                field_type = input("   Data type (text/number, default=text): ").strip().lower()

                # Regex pattern handling
                regex_pattern = None
                if input("   Add regex extraction pattern? (yes/no): ").lower() == 'yes':
                    while True:  # Regex validation loop
                        regex_pattern = input("   Enter regex pattern (e.g. r'\\$(\\d+)' for prices): ").strip()
                        try:
                            re.compile(regex_pattern)
                            break
                        except re.error as e:
                            print(f"     Invalid regex: {e}")
                            print("     Please try again or leave blank to skip")

                # Build field definition
                sel = {"tag": field_tag, "attributes": {}}
                if field_cls:
                    sel["attributes"]["class"] = field_cls

                field_def = {
                    "name": field_name,
                    "selector": sel,
                    "type": "number" if field_type == 'number' else None
                }
                if regex_pattern:
                    field_def["regex"] = regex_pattern

                fields.append(field_def)

            print("\n--- Export Settings ---")
            print("Available fields:", ", ".join([f["name"] for f in fields]))
            order = input("Enter field order (comma-separated, or blank for default): ").strip()
            export_order = [f.strip() for f in order.split(",")] if order else None

            # Final template assembly
            template = {
                "record_container": container,
                "fields": fields,
                "export_order": export_order
            }

            # Save template to file
            try:
                with open(template_file_path, "w", encoding="utf-8") as f:
                    json.dump(template, f, indent=2)
                print(f"\nTemplate '{name}' saved successfully.")
            except (IOError, OSError) as e:
                logging.error(f"Template save failed for '{name}': {e}", exc_info=True)
                print(f"\nFailed to save template: An I/O error occurred. Details: {e}")
            except Exception as e:
                logging.error(f"An unexpected error occurred saving template '{name}': {e}", exc_info=True)
                print(f"\nFailed to save template: An unexpected error occurred. Details: {e}")

            # Prompt to create another template
            another = input("\nCreate another template? (yes/no): ").lower()
            if another != 'yes':
                print("Returning to template management menu.")
                break  # Exit main template creation loop

    def delete_template(self, name):
        """
        Delete a template file

        Args:
            name (str): Name of template to delete (without .json extension)

        Returns:
            bool: True if deletion succeeded
        """
        # First, check if the template is a built-in one which cannot be deleted
        if name in BuiltInTemplates.list_templates():
            print(f"Error: Cannot delete built-in template '{name}'.")
            return False

        # If it's not a built-in template, proceed to check if the user-created file exists
        template_path = self.templates_dir / f"{name}.json"
        try:
            if not template_path.exists():
                print(f"Error: Template '{name}' does not exist.")
                return False

            template_path.unlink()
            print(f"The Template '{name}' has been deleted successfully.")
            return True
        except FileNotFoundError: # Should be caught by exists() check, but good for robustness
            logging.error(f"Template '{name}.json' not found during deletion: {template_path}", exc_info=True)
            print(f"Error: Template '{name}' not found. It might have been deleted already.")
        except (IOError, OSError) as e:
            logging.error(f"Template deletion failed for '{name}' due to I/O error: {e}", exc_info=True)
            print(f"Could not delete template '{name}': Check file permissions or if it's in use. Details: {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred deleting template '{name}': {e}", exc_info=True)
            print(f"An unexpected error occurred while deleting template '{name}': {e}")
        return False

    def modify_template(self, name):
        """
        Modify an existing template

        Args:
            name (str): Name of template to modify
        """
        if name in BuiltInTemplates.list_templates():
            print(f"Error: Built-in template '{name}' cannot be modified.")
            return

        template = self.load_template(name)
        if not template:
            return # load_template already prints error

        print(f"\n--- Modifying Template: {name} ---")
        print("Current configuration:")
        print(json.dumps(template, indent=2))

        print("\nContainer Settings:")
        new_tag = input(f"Tag [{template['record_container']['tag']}]: ").strip()
        if new_tag:
            template['record_container']['tag'] = new_tag

        new_class = input(f"Class [{template['record_container']['attributes'].get('class', '')}]: ").strip()
        if new_class:
            template['record_container']['attributes']['class'] = new_class
        elif 'class' in template['record_container']['attributes'] and not new_class:
            del template['record_container']['attributes']['class']

        print("\nField Settings:")
        # Allow adding/removing fields is more complex, so we'll just modify existing fields for now
        # For a full implementation, you'd need options to 'add new field' or 'delete field'
        for field in template['fields']:
            print(f"\nField: {field['name']}")
            new_name = input(f"New name [{field['name']}]: ").strip()
            if new_name:
                field['name'] = new_name

            new_tag = input(f"Tag [{field['selector']['tag']}]: ").strip()
            if new_tag:
                field['selector']['tag'] = new_tag

            current_class = field['selector']['attributes'].get('class', '')
            new_class = input(f"Class [{current_class}]: ").strip()
            if new_class:
                field['selector']['attributes']['class'] = new_class
            elif 'class' in field['selector']['attributes'] and not new_class:
                del field['selector']['attributes']['class']

            current_type = field.get('type', 'text')
            new_type = input(f"Type (text/number) [{current_type}]: ").strip().lower()
            if new_type in ('text', 'number'):
                field['type'] = new_type if new_type != 'text' else None

            current_regex = field.get('regex', '')
            if input(f"Modify regex pattern (current: '{current_regex}')? (yes/no): ").lower() == 'yes':
                while True:
                    regex_pattern = input("   Enter new regex pattern (or leave blank to remove): ").strip()
                    if not regex_pattern:
                        if 'regex' in field:
                            del field['regex']
                        break
                    try:
                        re.compile(regex_pattern)
                        field['regex'] = regex_pattern
                        break
                    except re.error as e:
                        print(f"     Invalid regex: {e}")
                        print("     Please try again or leave blank to remove regex.")
            elif not current_regex: # If no regex currently and user didn't want to add
                pass # Do nothing

        print("\nCurrent export order:", template.get('export_order', 'default'))
        new_order = input("Enter new field order (comma-separated, or blank to keep): ").strip()
        if new_order:
            template['export_order'] = [f.strip() for f in new_order.split(",")]
        elif 'export_order' in template and not new_order: # Allow removing custom order
            del template['export_order']

        try:
            with open(self.templates_dir / f"{name}.json", "w", encoding="utf-8") as f:
                json.dump(template, f, indent=2)
            print(f"\nTemplate '{name}' updated successfully.")
        except (IOError, OSError) as e:
            logging.error(f"Template update failed for '{name}': {e}", exc_info=True)
            print(f"\nFailed to update template: An I/O error occurred. Details: {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred updating template '{name}': {e}", exc_info=True)
            print(f"An unexpected error occurred while updating template '{name}': {e}")