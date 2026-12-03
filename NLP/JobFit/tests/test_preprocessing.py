
from backend.app.services.preprocessing import clean_job_description


def test_empty_text():
    assert clean_job_description("") == ""


def test_remove_extra_spaces():
    text = "Python    Developer"
    assert clean_job_description(text) == "Python Developer"


def test_normalize_line_endings():
    text = "Python\r\nDeveloper"
    assert clean_job_description(text) == "Python\nDeveloper"


def test_preserve_special_characters():
    text = "Skills: C++, C#, .NET"
    assert clean_job_description(text) == text


def test_remove_excessive_blank_lines():
    text = "Python\n\n\n\nDeveloper"
    assert clean_job_description(text) == "Python\n\nDeveloper"
