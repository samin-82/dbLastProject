from django import forms
from datetime import datetime

# تعریف فیلدها برای هر کالکشن (برای UI)
COLLECTIONS = {
    "patients": {
        "pk": "patient_id",
        "fields": [
            ("patient_id", forms.IntegerField()),
            ("full_name", forms.CharField(max_length=200)),
            ("gender", forms.ChoiceField(choices=[("Male","Male"), ("Female","Female"), ("Other","Other")])),
            ("birth_date", forms.DateField(help_text="YYYY-MM-DD")),
            ("phone", forms.CharField(max_length=50, required=False)),
            ("address", forms.CharField(max_length=300, required=False)),
        ],
    },
    "doctors": {
        "pk": "doctor_id",
        "fields": [
            ("doctor_id", forms.IntegerField()),
            ("full_name", forms.CharField(max_length=200)),
            ("specialty", forms.CharField(max_length=200)),
            ("phone", forms.CharField(max_length=50, required=False)),
            ("active", forms.BooleanField(required=False)),
        ],
    },
    "visits": {
        "pk": "record_id",
        "fields": [
            ("record_id", forms.IntegerField()),
            ("patient_id", forms.IntegerField()),
            ("doctor_id", forms.IntegerField()),
            ("record_date", forms.DateTimeField(help_text="YYYY-MM-DD HH:MM:SS")),
            ("record_type", forms.ChoiceField(choices=[("Visit","Visit"), ("Emergency","Emergency"), ("FollowUp","FollowUp"), ("Admission","Admission")])),
            ("symptoms", forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))),
            ("diagnosis", forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))),
        ],
    },
    "payments": {
        "pk": "payment_id",
        "fields": [
            ("payment_id", forms.IntegerField()),
            ("patient_id", forms.IntegerField()),
            ("record_id", forms.IntegerField()),
            ("amount", forms.FloatField()),
            ("status", forms.ChoiceField(choices=[("Unpaid","Unpaid"), ("Paid","Paid"), ("Partial","Partial")])),
            ("created_at", forms.DateTimeField(help_text="YYYY-MM-DD HH:MM:SS")),
        ],
    },
}

def make_form(collection_name: str):
    meta = COLLECTIONS[collection_name]
    form_fields = {name: field for name, field in meta["fields"]}
    return type(f"{collection_name.title()}Form", (forms.Form,), form_fields)

def to_mongo_doc(cleaned_data: dict):
    """
    تبدیل بعضی فیلدها (Date/DateTime) به datetime استاندارد برای مونگو
    """
    doc = dict(cleaned_data)
    # forms.DateField => date، forms.DateTimeField => datetime
    for k, v in list(doc.items()):
        if hasattr(v, "year") and hasattr(v, "month") and hasattr(v, "day"):
            # اگر date بود، به datetime تبدیلش کن (00:00)
            if isinstance(v, datetime) is False and v is not None:
                doc[k] = datetime(v.year, v.month, v.day)
    return doc
