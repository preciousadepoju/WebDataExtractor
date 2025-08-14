Web Data Extractor CLI
A robust command-line interface (CLI) tool designed to extract structured information from HTML files. This project focuses on providing a flexible and user-friendly way to define extraction rules, process data, and generate insightful reports.

Features
HTML Data Processing: Efficiently processes HTML files to extract specific data points.

Customizable Extraction Templates:

Generate Templates: Create reusable data extraction templates to define how information should be scraped.

Manage Templates: Easily modify or delete existing templates to adapt to changing website structures.

Flexible Data Parsing: Implements advanced data parsing using regular expressions and text processing to precisely capture desired information.

Multiple Data Formats & Encoding Schemes: Handles various output data formats (CSV, JSON) and supports different HTML file encoding schemes for broad compatibility.

Data Validation: Validates extracted data for completeness and accuracy against template specifications, ensuring high data quality.

Comprehensive Reporting: Produces detailed extraction reports that include data quality assessments and processing statistics, giving you insights into your scraping operations.

Interactive CLI: A user-friendly command-line interface guides you through the entire extraction process.

Project Structure
├── web_data_extractor/
│   ├── __init__.py
│   ├── main.py             # Main application entry point
│   ├── __pycache__/        # Python-generated cache files
│   ├── cli/
│   │   ├── __init__.py
│   │   └── interface.py    # CLI logic
│   ├── core/
│   │   ├── __init__.py
│   │   └── extractor.py    # HTML parsing logic
│   ├── data_handlers/
│   │   ├── __init__.py
│   │   ├── validator.py    # Data validation
│   │   ├── exporters.py    # Data export
│   │   └── reporter.py     # Report generation
│   ├── logs/
│   │   └── app_errors.log  # Application error log
│   ├── templates/
│   │   ├── __init__.py
│   │   ├── manager.py      # Template management
│   │   └── builtin.py      # Built-in templates
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_extractor.py
│   │   ├── test_template_manager.py
│   │   ├── test_builtin_templates.py
│   │   ├── test_validator.py
│   │   ├── test_exporters.py
│   │   └── test_validation_utils.py
│   └── utils/
│       ├── __init__.py
│       ├── validation.py   # Input validation helpers
│       └── constants.py    # Common constants
└── README.md               # Project documentation

How to Set Up and Run
Save the files: Create the directory structure as shown above and save each code block into its respective file.

Navigate to the project root directory: Open your terminal or command prompt and navigate to the web_data_extractor directory:

cd path/to/web_data_extractor

Run the application: Execute the main.py file, specifying its path within the project:

python main.py

Usage
Once the application starts, you will be presented with a main menu:

Load HTML file: Prompts you to enter the path to an HTML file and select its encoding.

you can use these sample HTML files with the built-in templates:

ecommerce_sample_raw.html with the ecommerce template, news.html with the news template and contacts.html with the contacts template

Manage Templates:

c. Create New Template: Guides you through defining a new custom template (record container, fields, regex, export order).

m. Modify Existing Template: Allows you to edit your custom templates.

d. Delete Template: Removes a custom template.

b. Back to Main Menu: Returns to the main menu.

Extract data from loaded file: Uses the currently selected template to extract data from the loaded HTML file.

Export extracted data: Exports the extracted records to either CSV or JSON format.The extracted data will be saved in the web_data_extractor file/package

Generate extraction report: Provides statistics on the extraction process, including validation issues.

Exit: Quits the application.

Example Workflow
Run the application as described above.

Choose 1 to "Load HTML file". Provide the path to an HTML file (e.g., a local example.html).

Choose 2 to "Manage Templates".

Select c to "Create New Template". Follow the prompts to define your extraction rules.

Alternatively, you can select one of the built-in templates by its number.

Once a template is loaded/created, return to the main menu (b).

Choose 3 to "Extract data from loaded file".

Choose 4 to "Export extracted data" and select csv or json.

Choose 5 to "Generate extraction report" to see a summary of the extracted data.

Running Tests
To run the unit tests for this project, first navigate to the web_data_extractor directory and then run the following command:

python -m unittest discover tests

This command will discover and run all test files within the web_data_extractor/tests/ directory.

Error Logging
Errors are logged to web_data_extractor/logs/app_errors.log for debugging purposes. If the application crashes unexpectedly, check this file for detailed error messages.