"""upload_check.check: required and recommended items from one reading (the model stood in for)."""
from PIL import Image

from apartment_estimator import upload_check
from apartment_estimator.upload_check import Reading

FULL = dict(neighbourhood="saburtalo", area_m2=120, floor=4, floors_total=7, building="old", rooms=4, bedrooms=3,
            street="Kostava St", house_number="63", old_building_type="stalin", complex_name=None, developer=None,
            new_condition="not_stated", outdoor="with_m2", lift="yes", legal_status="residential", year="not_stated",
            special_cases_mentioned=True,
            photo_kinds=["outside", "living_room", "bedroom", "kitchen", "bathroom"])


class Fake:
    def __init__(self, reading):
        self.reading, self.seen = reading, None

    def with_structured_output(self, schema):
        return self

    def invoke(self, messages):
        self.seen = messages[0]["content"]
        return self.reading


def photos(tmp_path, n):
    out = []
    for i in range(n):
        p = tmp_path / f"{i}.jpg"
        Image.new("RGB", (2000, 1500), "white").save(p)
        out.append(str(p))
    return out


def run(tmp_path, n=5, **over):
    model = Fake(Reading(**(FULL | over)))
    return upload_check.check("text", photos(tmp_path, n), model=model), model


def test_a_complete_old_flat_lacks_nothing(tmp_path):
    got, model = run(tmp_path)
    assert got["can_price"] and got["missing_required"] == [] and got["missing_recommended"] == []
    assert got["found"]["neighbourhood"] == "Saburtalo" and got["photos"]["outside"] == 1
    assert len(model.seen) == 6  # the prompt and 5 photos


def test_photos_are_sent_small(tmp_path):
    import base64, io
    _, model = run(tmp_path, n=1, photo_kinds=["kitchen"])
    data = base64.b64decode(model.seen[1]["image_url"]["url"].split(",", 1)[1])
    assert max(Image.open(io.BytesIO(data)).size) == upload_check.PHOTO_SIZE


def test_missing_facts_block_the_price(tmp_path):
    got, _ = run(tmp_path, neighbourhood="atlantis", floor=None, building="not_stated",
                 photo_kinds=["outside", "view", "document", "other", "other"])
    assert not got["can_price"]
    assert [m["item"] for m in got["missing_required"]] == ["neighbourhood", "floor", "building", "interior_photos"]


def test_what_a_thin_upload_is_told(tmp_path):
    got, _ = run(tmp_path, n=2, street=None, old_building_type="not_stated", rooms=None, bedrooms=None,
                 lift="not_stated", legal_status="not_stated", special_cases_mentioned=False, outdoor="without_m2",
                 photo_kinds=["living_room", "kitchen"])
    assert [m["item"] for m in got["missing_recommended"]] == [
        "outside_photo", "inside_photos", "building_type", "address", "terrace_m2", "rooms", "lift", "legal_status",
        "special_cases"]
    assert "the bathroom, each room" in got["missing_recommended"][1]["message"]


def test_a_new_flat_is_asked_for_its_complex_state_and_year(tmp_path):
    got, _ = run(tmp_path, building="new", old_building_type="not_stated")
    assert [m["item"] for m in got["missing_recommended"]] == ["complex", "condition", "year"]
