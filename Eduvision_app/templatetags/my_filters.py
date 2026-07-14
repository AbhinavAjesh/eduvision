from django import template

register = template.Library()

from django import template
from Eduvision_app.views import get_teaching_suggestion

register = template.Library()

@register.filter(name="teaching_suggestion")
def teaching_suggestion(message):
    return get_teaching_suggestion(message)

@register.filter(name="get_item")
def get_item(dictionary, key):
    return dictionary.get(key)