from django import template

register = template.Library()


@register.filter
def get_field(form, name):
    try:
        return form[name]
    except KeyError:
        return ''


@register.filter
def get_field_label(form, name):
    try:
        return form.fields[name].label
    except (KeyError, AttributeError):
        return name
