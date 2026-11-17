from draftiq.models import Hero

def find_heroes(text: str, heroes: dict[int, Hero]) -> list[int]:


    return [hero.id for hero in heroes.values() if text.lower() in hero.aliases]

