from jsondiff import diff

def test_no_changes():
    assert diff({"a": 1}, {"a": 1}) == []

def test_added_key():
    c = diff({"a": 1}, {"a": 1, "b": 2})
    assert len(c) == 1 and c[0]["op"] == "added" and c[0]["path"] == "b"

def test_removed_key():
    c = diff({"a": 1, "b": 2}, {"a": 1})
    assert any(x["op"] == "removed" and x["path"] == "b" for x in c)

def test_changed_value():
    c = diff({"x": "hello"}, {"x": "world"})
    assert c[0]["op"] == "changed"
    assert c[0]["old"] == "hello"
    assert c[0]["new"] == "world"

def test_nested():
    c = diff({"a": {"b": 1}}, {"a": {"b": 2}})
    assert c[0]["path"] == "a.b"

def test_list_diff():
    c = diff([1, 2, 3], [1, 9, 3])
    assert any(x["path"] == "[1]" for x in c)

def test_type_change():
    c = diff({"v": "str"}, {"v": 42})
    assert c[0]["op"] == "changed"
