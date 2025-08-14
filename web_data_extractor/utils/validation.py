# web_data_extractor/utils/validation.py

def validate_menu_choice(input_str):
    """Validate main menu choice is between 1-6"""
    return input_str.isdigit() and 1 <= int(input_str) <= 6

def validate_template_choice(input_str, template_count):
    """Validate template selection input"""
    return input_str.lower() == 'back' or (input_str.isdigit() and 1 <= int(input_str) <= template_count)

def validate_export_format(input_str):
    """Validate export format is either csv or json"""
    return input_str.lower() in ('csv', 'json')

def validate_template_name(input_str, existing_templates):
    """Validate template name exists for deletion/modification"""
    return input_str in existing_templates

def validate_load_option(input_str):
    """Validate load option is 1 (only custom files now)"""
    return input_str == '1'

