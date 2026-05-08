import os

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage


def save_temp_file(uploaded_file, folder="staging"):
    path = os.path.join(folder, uploaded_file.name)

    saved_path = default_storage.save(path, ContentFile(uploaded_file.read()))
    return saved_path