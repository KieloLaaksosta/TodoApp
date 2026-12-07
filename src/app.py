from flask import (
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for
)
from config import app
from entities.reference import (
    Reference,
    ReferenceValidationError,
)
from entities.field import (
    FIELDS,
    REF_TYPES,
)
from entities.search import Search, SearchValidationError
from repositories.bibtex_repository import (
    create_references_bib_file,
    generate_bibtex,
)
from repositories.reference_repository import (
    add_reference,
    delete_reference,
    get_reference,
    get_references,
    update_reference,
    add_description,
    multi_delete_references,
    multi_get_references
)
from repositories.doi_repository import (
    get_metadata,
    extract_doi
)
from repositories.search_repository import search_references
from utils import current_year

@app.route("/", methods=["GET"])
def render_home():
    references = get_references()

    return render_template(
        "index.html",
        references=references,
        ref_types=REF_TYPES.values(),
        fields=FIELDS.values(),
        current_year=current_year(),
        has_advanced=False
    )

@app.route("/search", methods=["GET"])
def reference_search():
    try:
        search = Search.from_form(request.args)
    except SearchValidationError as e:
        flash(e.args[0])
        return redirect("/")

    references = search_references(search)

    search_query = request.args.get("search", "")
    reference_type = request.args.get("reference_type", "all")
    searched_field = request.args.get("searched_field", "all")
    year_min = request.args.get("year_min", "1900")
    year_max = request.args.get("year_max", str(current_year()))

    return render_template(
        "index.html",
        references=references,
        ref_types=REF_TYPES.values(),
        fields=FIELDS.values(),
        current_year=current_year(),
        search_query=search_query,
        reference_type=reference_type,
        searched_field=searched_field,
        year_min=year_min,
        year_max=year_max,
        has_advanced=True
    )

@app.route("/new_reference")
def new_reference():
    return render_template(
        "new_reference.html",
        current_year=current_year(),
        ref_types=REF_TYPES.values(),
        metadata={}
    )

@app.route("/add_reference", methods=["POST"])
def reference_addition():
    try:
        reference = Reference.from_form(request.form)
    except ReferenceValidationError as e:
        flash(e.args[0])
        return redirect("/new_reference")
    try:
        add_reference(reference)
    except ValueError as e:
        flash(e.args[0])
        return redirect("/new_reference")

    flash("Reference added succesfully.")
    return redirect("/")

@app.route("/bibtex", methods=["POST"])
def selection_handler():
    selected = request.form.getlist("selected")
    if request.form["submit"] == "delete":
        if len(selected) == 0:
            flash("No references selected!")
            return redirect("/")
        multi_delete_references(selected)
        flash(f"Deleted references {", ".join(selected)}")
        return redirect("/")
    if request.form["submit"] == "bibtex":
        if len(selected) == 0:
            references = get_references()
            bibtex = generate_bibtex(references)
            return render_template("bibtex.html", bibtex=bibtex)
        references = multi_get_references(selected)
        bibtex = generate_bibtex(references)
        return render_template("bibtex.html", bibtex=bibtex)
    flash("Error")
    return redirect("/")

@app.route("/bibtex/download")
def download_bibtex():
    references = get_references()
    bibtex = generate_bibtex(references)
    path = create_references_bib_file(bibtex)
    return send_file(path, as_attachment=True)

@app.route("/delete_reference", methods=["POST"])
def reference_deletion():
    bibtex_key = request.form["bibtex_key"]
    delete_reference(bibtex_key)
    flash(f"Reference '{bibtex_key}' was deleted.")
    return redirect("/")

@app.route("/reference/<ref_key>")
def reference_page(ref_key):
    ref = get_reference(ref_key)
    return render_template("reference.html", ref=ref)

@app.route("/add_description/<ref_key>", methods=["POST"])
def description_addition(ref_key):
    description = request.form["description"]
    add_description(ref_key, description)
    return redirect("/reference/" + ref_key)

@app.route("/edit_reference/<ref_key>")
def edit_reference(ref_key):
    ref= get_reference(ref_key)
    old_key=ref.key
    return render_template(
        "edit_reference.html",
        ref_types=REF_TYPES.values(),
        ref=ref,
        old_key=old_key
    )

@app.route("/update_reference", methods=["POST"])
def update_reference_route():
    old_key= request.form.get("old_key")
    try:
        reference = Reference.from_form(request.form)
    except ReferenceValidationError as e:
        flash(e.args[0])
        return redirect(f"/edit_reference/{old_key}")
    try:
        update_reference(reference, old_key)
    except ValueError as e:
        flash(e.args[0])
        return redirect(f"/edit_reference/{old_key}")

    flash("Reference updated succesfully.")
    return redirect("/reference/" + reference.key)

@app.route("/search_acm", methods=["POST"])
def search_acm():
    url=request.form.get("url","")
    try:
        doi=extract_doi(url)
    except ValueError as e:
        flash(e.args[0])
        return redirect("/new_reference")

    return redirect(url_for("parse_metadata_route", doi=doi))

@app.route("/parse_metadata", methods=["POST", "GET"])
def parse_metadata_route():
    doi=request.args.get("doi") or request.form.get("doi","")
    try:
        metadata= get_metadata(doi)
    except ValueError as e:
        flash(e.args[0])
        return redirect("/new_reference")

    return render_template(
    "new_reference.html",
    current_year=current_year(),
    ref_types=REF_TYPES.values(),
    metadata=metadata
    )
