import os
import datetime
from bs4 import BeautifulSoup

# Specify your HTML file
html_file = 'movielist.html'
backup_file = 'movielist_all.html'

with open(html_file, 'r', encoding='utf-8') as file:
    soup = BeautifulSoup(file, 'html.parser')


def parse_date(date_string):
    """
    Parses "Sun May 21 22:58:54 IDT 2023" (timezone dropped) to datetime.
    """
    tokens = (date_string or '').split()
    if len(tokens) < 6:
        return datetime.datetime.min
    new_date_str = " ".join([tokens[0], tokens[1], tokens[2], tokens[3], tokens[-1]])
    try:
        return datetime.datetime.strptime(new_date_str, "%a %b %d %H:%M:%S %Y")
    except Exception:
        return datetime.datetime.min


def added_date(movie):
    link = movie.find('a')
    return parse_date(link.get('data-added', '') if link else '')


# Current MobileMovieSearchPlus template uses div.movie-card inside div.movie-grid;
# older versions used div.responsive directly under form#searchResults.
movie_divs = soup.find_all('div', class_='movie-card') or soup.find_all('div', class_='responsive')

if movie_divs:
    parent = movie_divs[0].parent
    sorted_movies = sorted(movie_divs, key=added_date, reverse=True)
    for movie in movie_divs:
        movie.extract()
    for movie in sorted_movies:
        parent.append(movie)
    print(f"Sorted {len(sorted_movies)} movies by date added (newest first).")
else:
    print("No movie entries found - file left unsorted.")

# Keep the unsorted export as backup, then write the sorted list
os.replace(html_file, backup_file)
with open(html_file, 'w', encoding='utf-8') as file:
    file.write(str(soup))

print(f"Saved '{html_file}'. Backup saved as '{backup_file}'.")
