# web_data_extractor/main.py

import logging
from pathlib import Path
from cli.interface import WebScraperCLI

# Get the absolute path to the directory containing main.py
current_file_dir = Path(__file__).parent

# Construct the path to the logs directory relative to main.py's location
log_dir = current_file_dir / "logs"

# Ensure the logs directory exists before configuring logging
log_dir.mkdir(exist_ok=True)

# Configure logging to write errors to a file and display them on the console
logging.basicConfig(filename=log_dir / 'app_errors.log', level=logging.ERROR,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# Main application entry point
if __name__ == "__main__":
    try:
        WebScraperCLI().run()
    except KeyboardInterrupt:
        print("\nOperation interrupted by user. Goodbye!")
    except Exception as e:
        logging.critical(f"A critical, unhandled error occurred: {e}", exc_info=True)
        # Print the correct log file path in the error message
        print(f"\nAn unexpected and critical error occurred. Please check '{log_dir / 'app_errors.log'}' for details.")
        print("Application terminated.")

