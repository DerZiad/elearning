ALLOWED_EXTENSIONS = {".jpeg", ".jpg", ".png"}


def rename_picture(photo):
    """Validate the extension and give the upload a hashed file name."""
    name = photo.name
    if "." not in name:
        raise ValueError("missing extension")
    stem, extension = name[: name.index(".")], name[name.index(".") :]
    if extension.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("unsupported extension")
    photo.name = str(hash(stem)) + extension
    return photo
