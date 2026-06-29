import requests
from bs4 import BeautifulSoup
import csv
import time

URL = "https://realpython.github.io/fake-jobs/"
HEADERS = {"User-Agent": "Mozilla/5.0 (Student Project Scraper)"}


def fetch_page(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as error:
        print("Error: could not connect to the website -", error)
        return None


def parse_jobs(html):
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.find_all("div", class_="card-content")

    jobs_list = []

    for card in job_cards:
        title_tag = card.find("h2", class_="title")
        company_tag = card.find("h3", class_="company")
        location_tag = card.find("p", class_="location")
        date_tag = card.find("time")
        link_tag = card.find("a", class_="card-footer-item")

        title = title_tag.text.strip() if title_tag else "Not listed"
        company = company_tag.text.strip() if company_tag else "Not listed"
        location = location_tag.text.strip() if location_tag else "Not listed"
        date_posted = date_tag.text.strip() if date_tag else "Not listed"
        link = link_tag["href"] if link_tag else "Not listed"

        jobs_list.append({
            "title": title,
            "company": company,
            "location": location,
            "link": link,
            "date_posted": date_posted
        })

    return jobs_list


def filter_by_keyword(jobs_list, keyword):
    keyword = keyword.lower()
    filtered = []

    for job in jobs_list:
        if keyword in job["title"].lower():
            filtered.append(job)

    return filtered


def save_to_csv(jobs_list, filename):
    if not jobs_list:
        print("No jobs to save.")
        return

    try:
        with open(filename, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["title", "company", "location", "link", "date_posted"])
            writer.writeheader()
            writer.writerows(jobs_list)
        print("Saved " + str(len(jobs_list)) + " jobs to " + filename)
    except IOError as error:
        print("Error: could not write the CSV file -", error)


print("Internship Scraper")
keyword = input("Enter a keyword to filter jobs (or press enter for all): ").strip()

print("Fetching page...")
html = fetch_page(URL)

if html:
    time.sleep(1)
    print("Parsing job listings...")
    all_jobs = parse_jobs(html)
    print("Found " + str(len(all_jobs)) + " total job listings.")

    if keyword:
        all_jobs = filter_by_keyword(all_jobs, keyword)
        print("Found " + str(len(all_jobs)) + " jobs matching '" + keyword + "'.")

    save_to_csv(all_jobs, "internship_results.csv")
else:
    print("Could not fetch the page, exiting.")