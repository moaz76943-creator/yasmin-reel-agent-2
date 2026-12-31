from qa.overlay_literal_gate import check

def test_double_escaped_title():
    assert not check(r"title('SAME PHOTO.\\nDIFFERENT COLORS.', 'note')")["pass"]
    assert check(r"title('SAME PHOTO.\nDIFFERENT COLORS.', 'note')")["pass"]
    assert not check(r"{title:'CHECK\\nYOUR SETTINGS'}")["pass"]
