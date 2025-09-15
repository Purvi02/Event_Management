from django import template

register = template.Library()

@register.filter(name='add_form_class')
def add_form_class(field, css):
    return field.as_widget(attrs={"class": css}) 