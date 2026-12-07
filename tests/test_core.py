import pytest
from xml.etree import ElementTree as ET

from shape_merge.core import PARAMETER_IDS, combine


def parameters(path):
    root = ET.parse(path).getroot()
    return {
        element.attrib["id"]: element.attrib
        for element in root.findall(".//param")
    }


def test_selected_parameters_are_copied(tmp_path, shape_files):
    head, body = shape_files
    output = tmp_path / "combined.xml"

    combine(head, body, output)

    head_params = parameters(head)
    output_params = parameters(output)

    for parameter_id in PARAMETER_IDS:
        key = str(parameter_id)
        if key in head_params:
            assert output_params[key] == head_params[key]


def test_unselected_body_parameters_are_preserved(tmp_path, shape_files):
    head, body = shape_files
    output = tmp_path / "combined.xml"

    combine(head, body, output)

    body_params = parameters(body)
    head_params = parameters(head)
    output_params = parameters(output)

    for key, body_value in body_params.items():
        if int(key) not in PARAMETER_IDS:
            if key not in head_params:
                assert output_params[key] == body_value


def test_output_is_valid_xml(tmp_path, shape_files):
    output = tmp_path / "combined.xml"

    combine(*shape_files, output)

    ET.parse(output)


def test_rejects_malformed_xml(tmp_path, shape_files):
    _, body = shape_files
    invalid = tmp_path / "invalid.xml"
    invalid.write_text("<linden_genepool>", encoding="utf-8")

    with pytest.raises(ValueError, match="Could not parse XML"):
        combine(invalid, body, tmp_path / "output.xml")


def test_rejects_missing_root_element(tmp_path, shape_files):
    _, body = shape_files
    invalid = tmp_path / "invalid.xml"
    invalid.write_text("<not_a_shape />", encoding="utf-8")

    with pytest.raises(ValueError, match="missing"):
        combine(invalid, body, tmp_path / "output.xml")


def test_rejects_missing_archetype(tmp_path, shape_files):
    _, body = shape_files
    invalid = tmp_path / "invalid.xml"
    invalid.write_text(
        "<linden_genepool version='1.0' />",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="archetype"):
        combine(invalid, body, tmp_path / "output.xml")