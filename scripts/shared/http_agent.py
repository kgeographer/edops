"""User-Agent strings for outside services (Wikipedia, Wikidata and the like) that ask clients to identify themselves.

The contact comes from the environment (EDOPS_CONTACT, read from .env if present) and is never kept in the code. Without it the
agent carries only the project URL, which those services accept as a contact.
"""
import os

SITE = 'https://edops.computingplace.org'


def user_agent(client, note=''):
    """e.g. user_agent('EDOP-Corpus/1.0') -> 'EDOP-Corpus/1.0 (https://edops.computingplace.org; <EDOPS_CONTACT>)'."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    contact = os.environ.get('EDOPS_CONTACT', '').strip()
    who = f'{SITE}; {contact}' if contact else SITE
    return f'{client} ({who})' + (f' {note}' if note else '')
