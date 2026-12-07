import re
import requests

def get_prefix(url):
    prefix_acm = 'https://dl.acm.org/doi/'
    prefix_doiorg = 'https://doi.org/'

    if url.startswith(prefix_acm):
        if not url[len(prefix_acm):].strip():
            raise ValueError('Invalid ACM URL')
        return prefix_acm

    if url.startswith(prefix_doiorg):
        if not url[len(prefix_doiorg):].strip():
            raise ValueError('Invalid DOI URL')
        return prefix_doiorg

    raise ValueError('Undefined URL')

def extract_doi(url):
    prefix = get_prefix(url)
    remaining = url.split(prefix, 1)[1]

    match = re.search(r'10\.\d{4,9}/\S+', remaining)
    if not match:
        raise ValueError('Invalid DOI')

    return match.group()

def valid_doi(doi):
    pattern=r'^10\.\d{4,9}/\S+$'

    if not re.match(pattern, doi):
        raise ValueError('Invalid DOI')

def generate_request_url(doi):
    return "https://api.crossref.org/works/"+doi

def get_json_file(request_url):
    try:
        response=requests.get(request_url, timeout=10)
        response.raise_for_status()
        return response.json()['message']
    except (requests.exceptions.RequestException, ValueError, KeyError) as exc:
        raise ValueError('No result') from exc

def get_authors(json_file):
    author_list=json_file.get('author', [])
    authors=[f"{a.get('family','')}, {a.get('given','')}" for a in author_list]
    return ' and '.join(authors)

def get_optional_fields(ref_type, json_file):
    article_types=('journal-article', 'proceedings-article')
    book_types=('book', 'monograph', 'edited-book', 'reference-book', 'book-chapter')

    if ref_type in article_types:
        return {
            "type": 'article',
            "journal": json_file.get('container-title',[None])[0],
            "volume": json_file.get('volume'),
            "pages": json_file.get('page')
        }
    if ref_type in book_types:
        return {
            "type": 'book',
            "publisher": json_file.get('publisher')
            }
    return {}

def get_metadata(doi):
    valid_doi(doi)

    request_url=generate_request_url(doi)

    json_file=get_json_file(request_url)

    ref_type=json_file['type']

    metadata={
        "author": get_authors(json_file),
        "title": (json_file.get('title') or [None])[0],
        "year": (json_file.get('published', {}).get('date-parts') or [[None]])[0][0],
    }

    metadata.update(get_optional_fields(ref_type, json_file))

    return metadata
