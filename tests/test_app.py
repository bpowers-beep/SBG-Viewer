import importlib.util
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_PATH = ROOT / "app.py"

spec = importlib.util.spec_from_file_location("app", APP_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_load_workbook_parses_edsby_csv():
    csv_bytes = io.BytesIO()
    csv_content = """Header Column,Unnamed: 1,Unnamed: 2,Unnamed: 3,Student ID,Overall Average,Assignment One,Assignment Two
, , , , , ,MS.Science.8:Standard A,MS.Science.8:Standard B
,,,,,,,,
,,,,,,,,
,,,,,,,,
,,,,,,,,
,,,,,,,,
,,,,,,,,
,,,,,,,,
, , , ,100469,92.0,RT,CT
, , , ,100470,88.0,CT,NE
""".replace(" ", "")
    csv_bytes.write(csv_content.encode("utf-8"))
    csv_bytes.seek(0)

    overview, assignments = app.load_workbook(csv_bytes.getvalue(), "example.csv")

    assert list(overview["Student ID"]) == ["100469", "100470"]
    assert list(overview["Overall Grade"]) == ["92.0", "88.0"]
    assert "Standard A" in assignments["Standard Name"].tolist()
    assert "Standard B" in assignments["Standard Name"].tolist()
    assert "Assignment One" in assignments["Assignment Name"].tolist()


def test_get_mastery_description():
    assert app.get_mastery_description("RT") == "🟢 Green (Mastery)"
    assert app.get_mastery_description("CT") == "🟡 Yellow (Proficient)"
    assert app.get_mastery_description("TS") == "🟠 Orange (Approaching)"
    assert app.get_mastery_description("NE") == "🔴 Red (No Evidence / Missing)"
    assert app.get_mastery_description("JS") == "⚪ White (Just Starting)"
