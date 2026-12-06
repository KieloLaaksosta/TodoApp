import requests
import re

def valid_acm(url):
    prefix='https://dl.acm.org/doi/'
    if not url.startswith(prefix) or not url[len(prefix):].strip():
        raise ValueError('Invalid ACM URL')

def extract_doi(url):
    valid_acm(url)
    doi=url.split('/doi/')[1]
    return doi

def valid_doi(doi):
    format=r'^10\.\d{4,9}/\S+$'
    
    if not re.match(format, doi):
        raise ValueError('Invalid DOI')

def generate_request_url(doi):
    return "https://api.crossref.org/works/"+doi

def get_json_file(request_url):
    try:
        response=requests.get(request_url)
        response.raise_for_status()
        return response.json()['message']
    except (requests.exceptions.RequestException, ValueError, KeyError):
        raise ValueError('No result')

def get_authors(json_file):
    author_list=json_file.get('author', [])
    authors=[f"{a.get('family','')}, {a.get('given','')}" for a in author_list]
    return ' and '.join(authors)

def get_optional_fields(type, json_file):
    if type=='article':
        return {
            "journal": json_file.get('container-title',[None])[0],
            "volume": json_file.get('volume'),
            "pages": json_file.get('page')
        }
    if type=='book':
        return {"publisher": json_file.get('publisher')}       

    return {}                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             

def get_metadata(doi):
    valid_doi(doi)

    request_url=generate_request_url(doi)

    json_file=get_json_file(request_url)

    ref_type=json_file['type'].split('-')[-1]

    metadata={
        "type": ref_type,
        "author": get_authors(json_file),
        "title": (json_file.get('title') or [None])[0],
        "year": (json_file.get('published', {}).get('date-parts') or [[None]])[0][0],
    }

    metadata.update(get_optional_fields(ref_type, json_file))

    return metadata

#python3 src/repositories/doi_repository.py