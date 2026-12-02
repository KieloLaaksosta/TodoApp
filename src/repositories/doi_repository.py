import requests
import json

def generate_request_url(doi):
    return "https://api.crossref.org/works/"+doi

def get_json_file(request_url):
    response=requests.get(request_url)
    return response.json()['message']

def get_authors(json_file):
    author_list=json_file['author']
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

def get_metadata(request_url):
    json_file=get_json_file(request_url)

    ref_type=json_file['type'].split('-')[-1]

    metadata={
        "type": ref_type,
        "author": get_authors(json_file),
        "title": json_file.get('title', [None])[0],
        "year": json_file.get('published', {}).get('date-parts', [[None]])[0][0],
    }

    metadata.update(get_optional_fields(ref_type, json_file))

    return metadata


print(get_metadata("https://api.crossref.org/works/10.1007/978-3-030-59706-1"))

#python3 src/repositories/doi_repository.py