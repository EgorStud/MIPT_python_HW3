import pytest
from scraper import get_book_data, scrape_books

def test_get_book_data_n_fields():
	"""
	Check that number of fields in book_info_dict is correct
	"""
	url = 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
	result = get_book_data(url)
	assert len(result.items()) == 12

def test_get_book_data_name_not_empty():
	"""
	Check that the name field in book_info_dict is not empty
	"""
	url = 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
	result = get_book_data(url)
	assert len(result['name']) > 0

def test_get_book_data_upc_not_empty():
	"""
	Check that the UPC field in book_info_dict is not empty
	"""
	url = 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
	result = get_book_data(url)
	assert len(result['UPC']) > 0

def test_scrape_books_n_books():
	"""
	Check that function found the correct amount of books on the site
	"""
	result = scrape_books(False, False)
	assert len(result) == 1000
