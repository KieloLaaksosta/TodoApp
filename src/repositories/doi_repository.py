import requests
import json

def generate_request_url(doi):
    return "https://api.crossref.org/works/"+doi

def get_metadata(request_url):
    response=requests.get(request_url)
    json_file=response.json()['message']
    type=json_file['type'].split('-')[1]
    title=json_file['title'][0]
    publisher=json_file['publisher']
    year=json_file['published']['date-parts'][0][0]

    print(f'{type}, {title}, {publisher}, {year}')


get_metadata("https://api.crossref.org/works/10.1145/2380552.2380613")

#python3 src/repositories/doi_repository.py