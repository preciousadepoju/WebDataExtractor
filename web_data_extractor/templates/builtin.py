# web_data_extractor/templates/builtin.py

class BuiltInTemplates:
    """Provides access to built-in extraction templates"""

    @staticmethod
    def list_templates():
        """Return names of available built-in templates"""
        return ['e-commerce_template', 'contact_template', 'news_template', 'book_catalog_template']

    @staticmethod
    def get_template(name):
        """
        Retrieve a built-in template by name

        Args:
            name (str): Name of the template to retrieve

        Returns:
            dict: Template definition or None if not found
        """
        templates = {
            'e-commerce_template': {
                "description": "For e-commerce product listings",
                "record_container": {"tag": "div", "attributes": {"class": "record"}},
                "fields": [
                    {"name": "title", "selector": {"tag": "h1", "attributes": {}}},
                    {
                        "name": "price",
                        "selector": {"tag": "span", "attributes": {"class": "price"}},
                        "type": "number",
                        "regex": r"(\d+\.\d{2})" # Removed '$' from regex, as validator expects clean number
                    },
                    {"name": "description", "selector": {"tag": "p", "attributes": {}}},
                    {
                        "name": "date",
                        "selector": {"tag": "span", "attributes": {"class": "date"}},
                        "regex": r"(\d{4}-\d{2}-\d{2})"
                    }
                ],
                "export_order": ["title", "price", "description", "date"]
            },
            'contact_template': {
                "description": "For contact information pages",
                "record_container": {"tag": "div", "attributes": {"class": "contact"}},
                "fields": [
                    {"name": "name", "selector": {"tag": "h2", "attributes": {}}},
                    {
                        "name": "email",
                        "selector": {"tag": "span", "attributes": {"class": "email"}},
                        "regex": r"([\w\.-]+@[\w\.-]+)" # More robust email regex
                    },
                    {
                        "name": "phone",
                        "selector": {"tag": "span", "attributes": {"class": "phone"}},
                        "regex": r"(\d{3}[-\.\s]?\d{3}[-\.\s]?\d{4})"
                    },
                    {
                        "name": "department",
                        "selector": {"tag": "span", "attributes": {"class": "dept"}},
                        "regex": r"\b(IT|HR|Finance|Marketing)\b"
                    }
                ],
                "export_order": ["name", "department", "email", "phone"]
            },
            'news_template': {
                "description": "For news articles and blog posts",
                "record_container": {"tag": "article", "attributes": {}},
                "fields": [
                    {"name": "headline", "selector": {"tag": "h1", "attributes": {}}},
                    {
                        "name": "author",
                        "selector": {"tag": "span", "attributes": {"class": "byline"}},
                        "regex": r"By\s+(.+)"
                    },
                    {
                        "name": "publish_date",
                        "selector": {"tag": "time", "attributes": {}},
                        "regex": r"(\w+\s\d{1,2},\s\d{4})"
                    },
                    {
                        "name": "content",
                        "selector": {"tag": "div", "attributes": {"class": "article-body"}},
                        "regex": r"^(.{100})" # Example: first 100 chars
                    }
                ],
                "export_order": ["headline", "author", "publish_date", "content"]
            },
            'book_catalog_template': {
                "description": "For library/bookstore listings",
                "record_container": {"tag": "div", "attributes": {"class": "book"}},
                "fields": [
                    {"name": "title", "selector": {"tag": "h3", "attributes": {}}},
                    {"name": "author", "selector": {"tag": "span", "attributes": {"class": "author"}}},
                    {
                        "name": "isbn",
                        "selector": {"tag": "span", "attributes": {"class": "isbn"}},
                        "regex": r"(\d{3}-\d-\d{3}-\d{5}-\d)"
                    },
                    {"name": "genre", "selector": {"tag": "span", "attributes": {"class": "genre"}}},
                    {
                        "name": "price",
                        "selector": {"tag": "span", "attributes": {"class": "price"}},
                        "type": "number",
                        "regex": r"\$(\d+\.\d{2})"
                    }
                ],
                "export_order": ["title", "author", "genre", "isbn", "price"]
            }
        }
        return templates.get(name)