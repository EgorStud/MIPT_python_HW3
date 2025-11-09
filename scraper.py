# Библиотеки, которые могут вам понадобиться
# При необходимости расширяйте список
import time
import requests
import schedule
import re
import json
from bs4 import BeautifulSoup
from tqdm import tqdm



def get_book_data(book_url: str, session=None) -> dict:
    """
    Getting information about concrete book

    Args:
        book_url (str): url of the page with book information
        session (requests.Session): Optional. Allows to run requests
        inside given session

    Returns:
        dict: Dictionary with book information

    Example:
        >> res = get_book_data(
    'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
    )
    """

    # НАЧАЛО ВАШЕГО РЕШЕНИЯ

    # Getting html data
    if (session != None):
        response = session.get(book_url)
    else:
        response = requests.get(book_url)

    response.encoding = 'utf-8'
    html_data = response.text
    soup = BeautifulSoup(html_data, 'lxml')

    # Getting book information
    book_info_dict = dict()
    rating_pattern = re.compile(r'star-rating.+\b')
    rating_dict = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
    in_stock_pattern = re.compile(r'(\d+)')

    # Getting main informantion
    main_info = soup.find('div', {'class': 'col-sm-6 product_main'})
    book_info_dict['name'] = main_info.find('h1').get_text()
    book_info_dict['price'] = main_info.find(
        'p',
        {'class': 'price_color'}
    ).get_text()
    book_info_dict['rating'] = rating_dict[main_info.find(
        'p',
        {'class': rating_pattern}
    ).get('class')[1]]
    book_info_dict['in_stock'] = int(re.search(
        in_stock_pattern,
        main_info.find(
            'p',
            {'class': 'instock availability'}
        ).get_text()
    ).group(0))

    # Getting Description
    try:
        descr_elem = soup.find(
            'div',
            {'id': 'product_description', 'class': 'sub-header'}
        ).find_next_sibling()
        if ((descr_elem.name == 'p') & (len(descr_elem.get_text()) > 0)):
            book_info_dict['description'] = descr_elem.get_text()
        else:
            book_info_dict['description'] = ''
    except:
        book_info_dict['description'] = ''

    # Getting additional information
    add_info = soup.find('table', {'class': 'table table-striped'})
    for row in add_info.find_all('tr'):
        if (row.find('th').get_text() == 'Availability'):
            book_info_dict[row.find('th').get_text()] = int(re.search(
                in_stock_pattern,
                row.find('td').get_text()
            ).group(0))
        elif (row.find('th').get_text() == 'Number of reviews'):
            book_info_dict[row.find('th').get_text()] = int(
                row.find('td').get_text()
            )
        else:
            book_info_dict[row.find('th').get_text()] = row.find(
                'td'
            ).get_text()

    result = book_info_dict
    return result

    # КОНЕЦ ВАШЕГО РЕШЕНИЯ


def scrape_books(save_txt_flg: bool, save_json_flg: bool) -> list:
    """
    Getting information about all books in the site

    Args:
        save_txt_flg (bool): Flag parameter.
            Set True to save the results in txt file in
            directory of this code
        save_json_flg (bool): Flag parameter.
            Set True to save the results in json file in
            current directory of this code

    Returns:
        list: list of dictionaries with information of all books

    Raises:

    Example:
        >> res = scrape_books(is_save=True)
    """

    # НАЧАЛО ВАШЕГО РЕШЕНИЯ

    # Base initializations
    main_url = 'http://books.toscrape.com'
    session = requests.Session()
    book_info_result = []

    # Getting number of pages (for progress monitoring)
    pager_pattern = re.compile(r'(\d+)')
    html_data = session.get(main_url).text
    soup = BeautifulSoup(html_data, 'lxml')
    n_pages = int(re.findall(
        pager_pattern,
        soup.find(
            'ul',
            {'class': 'pager'}
        ).find('li', {'class': 'current'}).get_text()
    )[1])

    # Getting list of links on pages of the site catalog
    page_links = [
        f"http://books.toscrape.com/catalogue/page-{i}.html"
        for i in range(1, n_pages + 1)
    ]

    # Getting list of links on books pages
    book_links = []
    for page_link in tqdm(page_links):
        soup = BeautifulSoup(session.get(page_link).text, 'lxml')

        # Getting links
        book_sources = soup.find_all(
            'li',
            {'class': 'col-xs-6 col-sm-4 col-md-3 col-lg-3'}
        )
        for book_src in book_sources:
            book_links.append(book_src.h3.a.get('href'))

    # Getting information of all books
    for book_link in tqdm(book_links):
        book_url = main_url + '/catalogue/' + book_link
        try:
            book_info_result.append(get_book_data(book_url, session))
        except Exception as exp:
            print(f"Error occured on the url {book_url}\nError: {exp}")

    # Saving the results in files if needed
    if (save_txt_flg == True):
        with open('books_data.txt', 'w', encoding='utf-8') as file:
            file.write(str(book_info_result))

    if (save_json_flg == True):
        with open('books_data.json', 'w', encoding='utf-8') as file:
            json.dump(book_info_result, file, ensure_ascii=False, indent='\t')

    result = book_info_result
    return result

    # КОНЕЦ ВАШЕГО РЕШЕНИЯ


# НАЧАЛО ВАШЕГО РЕШЕНИЯ

def getting_last_result():
    """
    Function allows to run the scrape_books function
    """
    print("The scrape_books function is running...")
    result = scrape_books(save_txt_flg=True, save_json_flg=False)
    print("The scrape_books function has finished")


def scheduler():
    """
    Main function of scheduler.
    Allows to run scrapping function at specific time
    """
    print("The scheduler is running...")

    while True:
        # Running all the ready tasks
        schedule.run_pending()

        # Calculating time to next start
        time_to_run = schedule.idle_seconds()

        # Setting sleep time to reduce the load
        if time_to_run is None:
            sleep_time = 3600
        elif time_to_run > 3600:
            sleep_time = 3600
        elif time_to_run > 600:
            sleep_time = 600
        elif time_to_run > 60:
            sleep_time = 60
        else:
            sleep_time = max(1, time_to_run)

        # Returning the status on the next check
        if sleep_time > 60:
            print(f"Next check will be in {sleep_time // 60} minutes")
        else:
            print(f"Next check will be in {sleep_time} seconds")

        # Sleeping until next check
        time.sleep(sleep_time)


# Setting schedule
schedule.every().day.at("19:00").do(getting_last_result)

# КОНЕЦ ВАШЕГО РЕШЕНИЯ


# Running the main program
if __name__ == "__main__":
    try:
        # Run scheduler
        scheduler()
    except KeyboardInterrupt:
        print("The scheduler was stopped")