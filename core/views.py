from django.shortcuts import render, redirect
from django.http import Http404
from django.urls import reverse
from bson.objectid import ObjectId  # فقط اگر با _id کار کردی
from .db import get_db
from .forms import COLLECTIONS, make_form, to_mongo_doc

def home(request):
    return render(request, "home.html", {"collections": list(COLLECTIONS.keys())})

def list_docs(request, collection):
    if collection not in COLLECTIONS:
        raise Http404("Unknown collection")

    db = get_db()
    meta = COLLECTIONS[collection]
    pk = meta["pk"]

    docs = list(db[collection].find({}, {"_id": 0}).sort(pk, 1))
    columns = [f[0] for f in meta["fields"]]
    return render(request, "list.html", {
        "collection": collection,
        "docs": docs,
        "columns": columns,
        "pk": pk,
    })

def create_doc(request, collection):
    if collection not in COLLECTIONS:
        raise Http404("Unknown collection")

    FormClass = make_form(collection)
    if request.method == "POST":
        form = FormClass(request.POST)
        if form.is_valid():
            db = get_db()
            doc = to_mongo_doc(form.cleaned_data)
            db[collection].insert_one(doc)
            return redirect(reverse("list_docs", args=[collection]))
    else:
        form = FormClass()

    return render(request, "form.html", {"collection": collection, "form": form, "mode": "create"})

def update_doc(request, collection, pk_value: int):
    if collection not in COLLECTIONS:
        raise Http404("Unknown collection")

    db = get_db()
    meta = COLLECTIONS[collection]
    pk = meta["pk"]

    existing = db[collection].find_one({pk: pk_value}, {"_id": 0})
    if not existing:
        raise Http404("Document not found")

    FormClass = make_form(collection)

    if request.method == "POST":
        form = FormClass(request.POST)
        if form.is_valid():
            doc = to_mongo_doc(form.cleaned_data)
            # معمولاً pk تغییر نمی‌کند؛ اگر تغییر داد، اینجا کنترل کن
            db[collection].update_one({pk: pk_value}, {"$set": doc})
            return redirect(reverse("list_docs", args=[collection]))
    else:
        form = FormClass(initial=existing)

    return render(request, "form.html", {"collection": collection, "form": form, "mode": "edit", "pk_value": pk_value})

def delete_doc(request, collection, pk_value: int):
    if collection not in COLLECTIONS:
        raise Http404("Unknown collection")

    db = get_db()
    meta = COLLECTIONS[collection]
    pk = meta["pk"]

    existing = db[collection].find_one({pk: pk_value}, {"_id": 0})
    if not existing:
        raise Http404("Document not found")

    if request.method == "POST":
        db[collection].delete_one({pk: pk_value})
        return redirect(reverse("list_docs", args=[collection]))

    return render(request, "confirm_delete.html", {"collection": collection, "pk": pk, "pk_value": pk_value, "doc": existing})

def reports(request):
    """
    خواندن view های ساخته‌شده داخل MongoDB:
    - view_unpaid_payments
    - view_doctor_workload
    """
    db = get_db()
    unpaid = list(db["view_unpaid_payments"].find({}, {"_id": 0}))
    workload = list(db["view_doctor_workload"].find({}, {"_id": 0}))
    return render(request, "reports.html", {"unpaid": unpaid, "workload": workload})
