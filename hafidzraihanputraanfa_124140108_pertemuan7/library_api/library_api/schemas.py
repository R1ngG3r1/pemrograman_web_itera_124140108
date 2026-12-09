from marshmallow import Schema, ValidationError, fields, validate


def validate_not_blank(value):
    if not value.strip():
        raise ValidationError("Teks tidak boleh kosong.")


class AuthorSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=[validate.Length(max=120), validate_not_blank],
    )


class BookSchema(Schema):
    id = fields.Integer(dump_only=True)
    title = fields.String(
        required=True,
        validate=[validate.Length(max=200), validate_not_blank],
    )
    publication_year = fields.Integer(
        required=True,
        strict=True,
        validate=validate.Range(min=1, max=9999),
    )
    author_id = fields.Integer(
        required=True,
        strict=True,
        validate=validate.Range(min=1, max=2147483647),
    )