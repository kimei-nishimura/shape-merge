from copy import deepcopy
from pathlib import Path
from xml.dom import minidom


PARAMETER_IDS = (
    682, 647, 193, 646, 773, 662, 629, 1, 18, 10, 14,
    690, 24, 196, 650, 880, 769, 21, 23, 765, 518, 664,
    35, 15, 22, 796,
    2, 517, 4, 759, 20, 11, 758, 27, 19, 6, 656,
    155, 653, 505, 799, 506, 659, 764, 25, 663,
    7, 17, 185, 760, 665, 12, 5, 13, 8,
)

def _find_parameter(archetype, parameter_id):
    for node in archetype.getElementsByTagName("param"):
        if node.getAttribute("id") == str(parameter_id):
            return node
    return None


def _remove_whitespace_nodes(node):
    for child in list(node.childNodes):
        if child.nodeType == child.TEXT_NODE and not child.data.strip():
            node.removeChild(child)
        elif child.nodeType == child.ELEMENT_NODE:
            _remove_whitespace_nodes(child)


def _parse_shape(path: Path):
    try:
        document = minidom.parse(str(path))
    except Exception as error:
        raise ValueError(f"Could not parse XML file '{path}': {error}") from error

    root = document.documentElement
    if root is None or root.tagName != "linden_genepool":
        raise ValueError(
            f"'{path}' is not a valid shape file: "
            "missing <linden_genepool> root element"
        )

    archetypes = [
        node
        for node in root.childNodes
        if node.nodeType == node.ELEMENT_NODE
        and node.tagName == "archetype"
    ]

    if len(archetypes) != 1:
        raise ValueError(
            f"'{path}' is not a valid shape file: "
            "expected exactly one <archetype> element"
        )

    return document, archetypes[0]


def combine(head_file: Path, body_file: Path, output_file: Path) -> None:
    head, head_archetype = _parse_shape(head_file)
    body, body_archetype = _parse_shape(body_file)

    for parameter_id in PARAMETER_IDS:
        source = _find_parameter(head_archetype, parameter_id)
        target = _find_parameter(body_archetype, parameter_id)

        if target is not None:
            replacement = (
                source.cloneNode(deep=True)
                if source is not None
                else None
            )

            if replacement is not None:
                target.parentNode.replaceChild(replacement, target)
            else:
                target.parentNode.removeChild(target)

        elif source is not None:
            # Add missing selected parameters before the first non-param element.
            first_non_param = next(
                (
                    child
                    for child in body_archetype.childNodes
                    if (
                        child.nodeType == child.ELEMENT_NODE
                        and child.tagName != "param"
                    )
                ),
                None,
            )

            replacement = source.cloneNode(deep=True)

            if first_non_param is not None:
                body_archetype.insertBefore(replacement, first_non_param)
            else:
                body_archetype.appendChild(replacement)

    _remove_whitespace_nodes(body)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_bytes(
        body.toprettyxml(indent="    ", newl="\n", encoding="utf-8")
    )

    head.unlink()
    body.unlink()