# web_data_extractor/tests/test_extractor.py

import unittest
from core.extractor import HTMLDataExtractor # FIX: Absolute import

class TestHTMLDataExtractor(unittest.TestCase):

    def setUp(self):
        # Initialize the extractor for each test
        self.extractor = HTMLDataExtractor()

    def test_basic_extraction(self):
        # Test a simple HTML structure with a basic template
        html_content = """
        <div class="record">
            <h1>Product A</h1>
            <span class="price">$19.99</span>
            <p>Description for product A.</p>
        </div>
        <div class="record">
            <h1>Product B</h1>
            <span class="price">$29.50</span>
            <p>Description for product B.</p>
        </div>
        """
        template = {
            "record_container": {"tag": "div", "attributes": {"class": "record"}},
            "fields": [
                {"name": "title", "selector": {"tag": "h1", "attributes": {}}},
                {"name": "price", "selector": {"tag": "span", "attributes": {"class": "price"}}},
                {"name": "description", "selector": {"tag": "p", "attributes": {}}}
            ]
        }
        self.extractor.template = template
        self.extractor.feed(html_content)
        records = self.extractor.records

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]['title'], 'Product A')
        self.assertEqual(records[0]['price'], '$19.99')
        self.assertEqual(records[1]['title'], 'Product B')
        self.assertEqual(records[1]['price'], '$29.50')

    def test_regex_extraction(self):
        # Test extraction with regex patterns
        html_content = """
        <div class="contact">
            <h2>John Doe</h2>
            <span class="email">john.doe@example.com</span>
            <span class="phone">555-123-4567</span>
        </div>
        """
        template = {
            "record_container": {"tag": "div", "attributes": {"class": "contact"}},
            "fields": [
                {"name": "name", "selector": {"tag": "h2", "attributes": {}}},
                {"name": "email", "selector": {"tag": "span", "attributes": {"class": "email"}}, "regex": r"([\w\.-]+@[\w\.-]+)"}, # Updated regex
                {"name": "phone", "selector": {"tag": "span", "attributes": {"class": "phone"}}, "regex": r"(\d{3}[-\.\s]?\d{3}[-\.\s]?\d{4})"}
            ]
        }
        self.extractor.template = template
        self.extractor.feed(html_content)
        records = self.extractor.records

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['name'], 'John Doe')
        self.assertEqual(records[0]['email'], 'john.doe@example.com')
        self.assertEqual(records[0]['phone'], '555-123-4567')

    def test_no_records_found(self):
        # Test when no records match the container
        html_content = """
        <div>
            <span>Some text</span>
        </div>
        """
        template = {
            "record_container": {"tag": "div", "attributes": {"class": "non-existent-record"}},
            "fields": [{"name": "text", "selector": {"tag": "span", "attributes": {}}}]
        }
        self.extractor.template = template
        self.extractor.feed(html_content)
        self.assertEqual(len(self.extractor.records), 0)

    def test_empty_html(self):
        # Test with empty HTML content
        html_content = ""
        template = {
            "record_container": {"tag": "div", "attributes": {"class": "record"}},
            "fields": [{"name": "title", "selector": {"tag": "h1", "attributes": {}}}]
        }
        self.extractor.template = template
        self.extractor.feed(html_content)
        self.assertEqual(len(self.extractor.records), 0)

    def test_nested_fields(self):
        # Test extraction from nested structures
        html_content = """
        <div class="item">
            <div class="details">
                <span class="name">Item Name</span>
                <span class="id">123</span>
            </div>
        </div>
        """
        template = {
            "record_container": {"tag": "div", "attributes": {"class": "item"}},
            "fields": [
                {"name": "item_name", "selector": {"tag": "span", "attributes": {"class": "name"}}},
                {"name": "item_id", "selector": {"tag": "span", "attributes": {"class": "id"}}}
            ]
        }
        self.extractor.template = template
        self.extractor.feed(html_content)
        records = self.extractor.records

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['item_name'], 'Item Name')
        self.assertEqual(records[0]['item_id'], '123')

    def test_multiple_data_in_field(self):
        # Test when a field might have multiple text nodes or nested tags
        html_content = """
        <div class="article">
            <p class="content">Part 1. <span>Part 2.</span> Part 3.</p>
        </div>
        """
        template = {
            "record_container": {"tag": "div", "attributes": {"class": "article"}},
            "fields": [
                {"name": "article_content", "selector": {"tag": "p", "attributes": {"class": "content"}}}
            ]
        }
        self.extractor.template = template
        self.extractor.feed(html_content)
        records = self.extractor.records

        self.assertEqual(len(records), 1)
        # The extractor should now join multiple data parts into a single string
        self.assertEqual(records[0]['article_content'], 'Part 1. Part 2. Part 3.')

if __name__ == '__main__':
    unittest.main()