# web_data_extractor/cli/interface.py

import logging
from pathlib import Path
from core.extractor import HTMLDataExtractor
from templates.manager import TemplateManager
from templates.builtin import BuiltInTemplates
from data_handlers.exporters import DataExporter
from data_handlers.validator import DataValidator # Although not directly used by CLI, good to import for context
from utils.validation import (
    validate_menu_choice,
    validate_template_choice,
    validate_export_format,
    validate_template_name,
    validate_load_option # Currently unused, but kept for completeness
)
from utils.constants import COMMON_ENCODINGS
from data_handlers.reporter import StatsReporter


class WebScraperCLI:
    """Interactive command-line interface for the web scraper"""

    def __init__(self):
        self.extractor = HTMLDataExtractor()
        self.template_manager = TemplateManager()
        self.template = None
        self.records = []
        self.filepath = None
        self.file_encoding = 'utf-8' # Default encoding

    def _get_input_with_retry(self, prompt, validation_func=None, max_attempts=3):
        """
        Helper method to get input with retries

        Args:
            prompt: Input prompt text
            validation_func: Function to validate input (returns True/False)
            max_attempts: Maximum attempts before giving up

        Returns:
            Validated user input or None if max attempts reached
        """
        for attempt in range(max_attempts):
            user_input = input(prompt).strip()
            if not validation_func or validation_func(user_input):
                return user_input
            print(f"Invalid input. Attempt {attempt + 1}/{max_attempts}")
        return None

    def load_file(self, max_attempts=3):
        """Load HTML file for processing with retries, allowing user to select encoding from a list"""
        print("\nLoad HTML File")
        print("--------------")

        for attempt in range(max_attempts):
            path_str = input(f"Attempt {attempt + 1}/{max_attempts}: Enter the path to the HTML file: ").strip()
            if not path_str:
                print("Input cannot be empty. Please provide a file path.")
                continue

            html_file_path = Path(path_str)

            try:
                if not html_file_path.exists():
                    print(f"Error: The file '{path_str}' does not exist.")
                    continue
                if not html_file_path.is_file():
                    print(f"Error: The path '{path_str}' is not a file.")
                    continue
                if html_file_path.suffix.lower() != '.html':
                    print(f"Error: The file '{path_str}' does not have a '.html' extension.")
                    continue

                # --- Encoding Selection ---
                print("\nChoose file encoding:")
                for i, enc in enumerate(COMMON_ENCODINGS, 1):
                    print(f"{i}. {enc}")
                print(f"Or press Enter to use default ({self.file_encoding})")

                selected_encoding = None
                while selected_encoding is None:
                    enc_choice = input("Enter choice number or press Enter for default: ").strip()
                    if not enc_choice:
                        selected_encoding = self.file_encoding # Use current default
                        print(f"Using default encoding: {selected_encoding}")
                        break
                    try:
                        idx = int(enc_choice) - 1
                        if 0 <= idx < len(COMMON_ENCODINGS):
                            selected_encoding = COMMON_ENCODINGS[idx]
                            print(f"Selected encoding: {selected_encoding}")
                            break
                        else:
                            print("Invalid choice. Please enter a number from the list.")
                    except ValueError:
                        print("Invalid input. Please enter a number or press Enter.")

                self.file_encoding = selected_encoding # Update the instance's encoding

                # Test opening the file with the specified encoding
                with open(html_file_path, 'r', encoding=self.file_encoding) as f:
                    f.read(1) # Try reading a byte to test encoding

                self.filepath = path_str
                print("The HTML File has been loaded successfully!.")
                return
            except UnicodeDecodeError:
                logging.error(f"Failed to load '{path_str}' with encoding '{self.file_encoding}'. Invalid characters found.", exc_info=True)
                print(f"Error: Failed to read file with encoding '{self.file_encoding}'. Please try loading again with a different encoding.")
            except (IOError, OSError) as e:
                logging.error(f"I/O error when loading HTML file '{path_str}': {e}", exc_info=True)
                print(f"Error: Could not access file '{path_str}'. Check permissions or if it's in use. Details: {e}")
            except Exception as e:
                logging.error(f"An unexpected error occurred when loading HTML file '{path_str}': {e}", exc_info=True)
                print(f"An unexpected error occurred while loading the file: {e}")
        print("Maximum attempts reached. Returning to main menu.")

    def run(self):
        """Main application loop"""
        print("\nWelcome to the Web Data Extractor CLI")
        print("Where you can Extract structured data from HTML files.\n")

        while True:
            print("\nMain Menu:")
            print("1. Load HTML file")
            print("2. Manage Templates")
            print("3. Extract data from loaded file")
            print("4. Export extracted data")
            print("5. Generate extraction report")
            print("6. Exit\n")

            choice = self._get_input_with_retry(
                "Please enter your choice (1-6): ",
                validate_menu_choice
            )

            if not choice:
                print("Too many invalid attempts. Returning to main menu.")
                continue

            if choice == '1':
                self.load_file()
            elif choice == '2':
                self.manage_templates()
            elif choice == '3':
                self.extract_data()
            elif choice == '4':
                self.export_data()
            elif choice == '5':
                self.report_stats()
            elif choice == '6':
                print("\nThank you for using the Web Data Extractor. Goodbye!")
                break

    def manage_templates(self):
        """Template management menu"""
        while True:
            built_in = BuiltInTemplates.list_templates()
            user_templates = self.template_manager.list_templates()
            all_templates = built_in + user_templates

            print("\nTemplate Management:")
            print("-------------------")
            print("Available Templates options to choose from:")

            if built_in:
                print("\nBuilt-in Templates:")
                for i, name in enumerate(built_in, 1):
                    template = BuiltInTemplates.get_template(name)
                    desc = template.get('description', 'No description')
                    print(f"{i}. {name} - {desc}")

            if user_templates:
                print("\nUser Templates:")
                for i, name in enumerate(user_templates, len(built_in) + 1):
                    print(f"{i}. {name}")

            print("\nActions:")
            print("c. Create New Template [press C and hit enter]")
            print("m. Modify Existing Template [press M and hit enter]")
            print("d. Delete Template [press D and hit enter]")
            print("b. Back to Main Menu [press B and hit enter]")

            choice = input("\nSelect template number or action: ").strip().lower()

            if choice == 'b':
                return
            elif choice == 'c':
                self.template_manager.create_template()
            elif choice == 'm':
                if not user_templates:
                    print("There are currently no user templates available to modify. You have to create one first")
                    continue

                template_name = self._get_input_with_retry(
                    "Enter name of template to modify: ",
                    lambda x: validate_template_name(x, user_templates)
                )
                if template_name:
                    self.template_manager.modify_template(template_name)
            elif choice == 'd':
                if not user_templates:
                    print("There are no user templates available to delete.")
                    continue

                template_name = self._get_input_with_retry(
                    "Enter name of template to delete: ",
                    lambda x: validate_template_name(x, user_templates)
                )
                if template_name:
                    confirm = input(f"Are you sure you want to delete '{template_name}'? (yes/no): ").lower()
                    if confirm == 'yes':
                        self.template_manager.delete_template(template_name)
                    else:
                        print("Template deletion cancelled.")
            else: # Handle numeric template selection
                try:
                    idx = int(choice) - 1
                    if 0 <= idx < len(all_templates):
                        name = all_templates[idx]
                        self.template = (BuiltInTemplates.get_template(name) if name in built_in
                                         else self.template_manager.load_template(name))
                        if self.template:
                            print(f"Template '{name}' has been loaded successfully!.")
                            return
                        # If template loading failed (e.g., malformed JSON), load_template already printed an error
                        # and returned None, so we just continue the loop here.
                    else:
                        print("Invalid selection number.")
                except ValueError:
                    print("Please enter a valid number or action.")

    def extract_data(self):
        """Extract data from loaded HTML using selected template"""
        if not self.filepath:
            print("Please load an HTML file first.")
            return
        if not self.template:
            print("Please select a template first.")
            return

        try:
            with open(self.filepath, 'r', encoding=self.file_encoding) as f:
                html = f.read()

            if not html.strip(): # Check if the HTML file is empty or only whitespace
                print("The loaded HTML file appears to be empty. No data to extract.")
                self.records = [] # Reset records if file is empty
                return

            self.extractor = HTMLDataExtractor() # Re-initialize extractor for fresh parse
            self.extractor.template = self.template
            self.extractor.feed(html)
            self.records = self.extractor.records

            print(f"\nExtraction complete! Found {len(self.records)} records.")
            if self.records:
                print("First record sample:")
                # Ensure we only try to access items if the first record is a dict
                if isinstance(self.records[0], dict):
                    sample_fields = list(self.records[0].items())[:4]
                    for k, v in sample_fields:
                        print(f"- {k}: {str(v)[:50]}{'...' if len(str(v)) > 50 else ''}")
                else:
                    print("Could not display sample: First record is not a dictionary or has an unexpected format.") # Fallback for unexpected format
            else:
                print("No records were extracted. This might indicate an issue with the template or HTML structure.")
        except FileNotFoundError:
            logging.error(f"HTML file not found during extraction: {self.filepath}", exc_info=True)
            print(f"Error: The HTML file '{self.filepath}' was not found.")
        except UnicodeDecodeError:
            logging.error(f"Failed to decode HTML file '{self.filepath}' with encoding '{self.file_encoding}'.", exc_info=True)
            print(f"Error: Failed to decode HTML file with the specified encoding '{self.file_encoding}'. Please ensure the correct encoding was selected when loading the file.")
        except (IOError, OSError) as e:
            logging.error(f"I/O error reading HTML file '{self.filepath}': {e}", exc_info=True)
            print(f"Error: Could not read HTML file '{self.filepath}'. Check permissions. Details: {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred during data extraction: {e}", exc_info=True)
            print(f"An unexpected error occurred during data extraction. Check 'logs/app_errors.log' for details. Details: {e}")

    def export_data(self):
        """Export extracted data to file with template-aware ordering"""
        if not self.records:
            print("There is currently no data to export. Please extract data first.")
            return

        file_format = self._get_input_with_retry(
            "Choose export format (csv/json): ",
            validate_export_format
        )

        if not file_format:
            print("Invalid format after multiple attempts. Now Cancelling export.")
            return

        # DataExporter.export now handles its own success/failure message printing
        DataExporter.export(self.records, file_format.lower(), self.template)

    def report_stats(self):
        """Generate and display extraction statistics"""
        if not self.records:
            print("there is currently No data available for reporting. Please extract data first")
            return

        StatsReporter.report(self.records, self.template)

