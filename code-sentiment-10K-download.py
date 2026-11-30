# Download Boeing's annual reports (Form 10-K) from SEC EDGAR and
# convert them to plain text. The SEC requires automated clients to
# identify themselves in the User-Agent header: put your own name and
# email address there before running this script.
import requests
import time
from bs4 import BeautifulSoup

HEADERS = {'User-Agent': 'Your Name your.name@example.com'}

# Every SEC filer has a Central Index Key (CIK). You can look it up
# at https://www.sec.gov/search-filings - Boeing's is 12927. The
# submissions API returns the filing history as JSON.
CIK = 12927
url = f'https://data.sec.gov/submissions/CIK{CIK:010d}.json'
filings = requests.get(url, headers=HEADERS).json()

# The 'recent' block contains parallel lists: one entry per filing.
# Gotcha: a frequent filer like Boeing has thousands of filings, so
# 'recent' only reaches a few years back; the rest of the history is
# split into additional JSON files listed under 'files'. We fetch
# those too, so our sample reaches back far enough.
blocks = [filings['filings']['recent']]
for extra in filings['filings']['files']:
    extra_url = 'https://data.sec.gov/submissions/' + extra['name']
    blocks.append(requests.get(extra_url, headers=HEADERS).json())

# Keep the 10-Ks for fiscal years 2016 and later.
tenks = [
    (block['reportDate'][i],       # Fiscal year end, e.g. 2024-12-31.
     block['filingDate'][i],       # Day the 10-K reached EDGAR.
     block['accessionNumber'][i],  # Unique filing identifier.
     block['primaryDocument'][i])  # Filename of the actual report.
    for block in blocks
    for i in range(len(block['form']))
    if block['form'][i] == '10-K' and block['reportDate'][i] >= '2016'
]

# Keep an index of what we downloaded: the filing date (the day the
# information became public) is what a return calculation must use,
# not the fiscal year end the report is about.
import pandas as pd
index = pd.DataFrame(tenks, columns=['report_date', 'filing_date',
                                     'accession', 'document'])
index['fiscal_year'] = index['report_date'].str[:4].astype(int)
index.to_csv('data-10K-BA-index.csv', index=False)

for report_date, filing_date, accession, document in tenks:
    fiscal_year = report_date[:4]
    # The documents of a filing live in a folder named after the
    # accession number without dashes.
    folder = accession.replace('-', '')
    doc_url = (f'https://www.sec.gov/Archives/edgar/data/'
               f'{CIK}/{folder}/{document}')
    html = requests.get(doc_url, headers=HEADERS).text

    # The filing is HTML; BeautifulSoup strips the markup. The
    # separator keeps words from running into each other.
    text = BeautifulSoup(html, 'html.parser').get_text(separator=' ')

    filename = f'data-10K-BA-{fiscal_year}.txt'
    # Save the text as UTF-8 on every system. The later scripts
    # read it as UTF-8 too. We say so explicitly, as Python on
    # Windows may assume another encoding.
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{filename}: {len(text.split())} words')

    # Be polite to the SEC's servers (their guideline is at most ten
    # requests per second; we stay far below that).
    time.sleep(0.5)
