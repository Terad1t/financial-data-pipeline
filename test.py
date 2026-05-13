import requests
import csv

import requests
from bs4 import BeautifulSoup

def decode_secret_message(url):
    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    text = soup.get_text()

    print(text)


def decode_secret_message(url):
    data = requests.get(url).text.splitlines()

    points = {}

    max_x = 0
    max_y = 0

    reader = csv.reader(data)

    for x, char, y in reader:
        x = int(x)
        y = int(y)

        points[(x, y)] = char

        max_x = max(max_x, x)
        max_y = max(max_y, y)

    for y in range(max_y, -1, -1):
        line = ""

        for x in range(max_x + 1):
            line += points.get((x, y), " ")

        print(line)

decode_secret_message("https://docs.google.com/document/d/e/2PACX-1vSvM5gDlNvt7npYHhp_XfsJvuntUhq184By5xO_pA4b_gCWeXb6dM6ZxwN8rE6S4ghUsCj2VKR21oEP/pub")