from careercast.resources import RESOURCES, links_for, links_markdown
from careercast.taxonomy import SKILLS


def test_every_skill_has_links():
    for skill in SKILLS:
        links = links_for(skill)
        assert len(links) >= 2, skill
        assert all(url.startswith("https://") for _, url in links), skill


def test_resources_only_use_known_skills():
    assert set(RESOURCES) <= set(SKILLS)


def test_markdown_format():
    md = links_markdown("A/B Testing")
    assert md.startswith("**Learn from:**") and "](https://" in md
    assert "A%2FB" in md or "A%2fB" in md  # slash is escaped in the search link
