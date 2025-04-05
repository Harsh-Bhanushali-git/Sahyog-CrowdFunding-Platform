from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter(name='add_class')
def add_class(field, css_class):
    """
    Add a CSS class to a Django form field
    Usage: {{ form.field|add_class:"form-control" }}
    """
    if field:
        existing_classes = field.field.widget.attrs.get('class', '')
        if existing_classes:
            css_class = f"{existing_classes} {css_class}"
        return field.as_widget(attrs={"class": css_class})
    return field

@register.filter(name='attr')
def set_attr(field, attr_string):
    """
    Add arbitrary attributes to a Django form field
    Usage: {{ form.field|attr:"data-something:value" }}
    """
    if field:
        attr_name, attr_value = attr_string.split(':', 1)
        attrs = {attr_name: attr_value}
        return field.as_widget(attrs=attrs)
    return field