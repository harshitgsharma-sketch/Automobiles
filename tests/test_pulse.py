import json, pathlib, xml.dom.minidom


def test_pulse_notes_and_feed():
    notes = json.loads(pathlib.Path("data/pulse.json").read_text())["notes"]
    assert notes and all(n["en"] and n["hi"] and n["source"].startswith("https://fada.in/") for n in notes)
    assert [n["month"] for n in notes] == sorted((n["month"] for n in notes), reverse=True)
    doc = xml.dom.minidom.parse("pulse.xml")
    assert len(doc.getElementsByTagName("item")) == len(notes)


def test_hindi_text_is_hindi():
    for n in json.loads(pathlib.Path("data/pulse.json").read_text())["notes"]:
        assert any("\u0900" <= ch <= "\u097f" for ch in " ".join(n["hi"]))
