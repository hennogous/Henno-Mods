"""Fixture resolver for hero tests on machines without the Firaxis Pantry."""

from pathlib import Path
from xml.etree import ElementTree

import audit_quarter_bases as bases

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"


def asset(name):
    if name in ("DIS_COM_Crate", "PROP_Scaffold_A"):
        # Only the visible states are consumed by the unit tests. The full
        # Quarter audit resolves the actual Pantry asset and checks its states.
        root = ElementTree.fromstring(
            "<Asset><m_GeometrySet><m_ModelInstances><Element><m_GroupStates/>"
            "</Element></m_ModelInstances></m_GeometrySet></Asset>"
        )
        groups = root.find(".//m_GroupStates")
        states = ("Construction",) if name == "PROP_Scaffold_A" else ("Worked", "Unworked")
        for state in states:
            groups.append(ElementTree.fromstring(
                f'<Element><m_StateName text="{state}"/><Element>'
                '<m_ParamName text="Visible"/><m_bValue>true</m_bValue></Element></Element>'
            ))
        return root
    return bases.xml(MOD / "Assets" / (name + ".ast"))
