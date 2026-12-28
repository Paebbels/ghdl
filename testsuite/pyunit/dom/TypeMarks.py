# =============================================================================
#               ____ _   _ ____  _          _
#  _ __  _   _ / ___| | | |  _ \| |      __| | ___  _ __ ___
# | '_ \| | | | |  _| |_| | | | | |     / _` |/ _ \| '_ ` _ \
# | |_) | |_| | |_| |  _  | |_| | |___ | (_| | (_) | | | | | |
# | .__/ \__, |\____|_| |_|____/|_____(_)__,_|\___/|_| |_| |_|
# |_|    |___/
# =============================================================================
# Authors:
#   Patrick Lehmann
#
# Testsuite:        Check libghdl IIR translation of type marks of constrained subtypes.
#
# License:
# ============================================================================
#  Copyright (C) 2026-2026 Tristan Gingold
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 2 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see <gnu.org/licenses>.
#
# SPDX-License-Identifier: GPL-2.0-or-later
# ============================================================================
from inspect import currentframe
from pathlib import Path
from textwrap import dedent
from unittest import TestCase

from pyVHDLModel.Formatting.VHDL import VHDLWriter
from pyVHDLModel.Object import Signal

from pyGHDL.dom.Name import SelectedName
from pyGHDL.dom.NonStandard import Design, Document
from pyGHDL.dom.Symbol import (
    SimpleSubtypeSymbol,
    ConstrainedScalarSubtypeSymbol,
    ConstrainedArraySubtypeSymbol,
    ConstrainedRecordSubtypeSymbol,
)

if __name__ == "__main__":  # pragma: no cover
    print("ERROR: you called a testcase declaration file as an executable module.")
    print("Use: 'python -m unitest <testcase module>'")
    exit(1)


class ExpandedNames(TestCase):
    """
    The type mark of a subtype indication with a constraint or a resolution indication lost its prefix: ``work.p.vec``
    arrived as ``vec``, if a constraint like ``(7 downto 0)`` follows.
    """

    _root = Path(__file__).resolve().parent

    @classmethod
    def setUpClass(cls) -> None:
        cls._design = Design()

    def parse(self, subtypeIndication: str) -> Signal:
        testName = currentframe().f_back.f_code.co_name[5:]
        filename = self._root / f"{self.__class__.__name__}_{testName}.vhdl"
        sourceCode = dedent(f"""\
            package q is
              signal s : {subtypeIndication};
            end package;
            """)
        document = Document(filename, sourceCode)
        self._design.Documents.append(document)

        (signal,) = document.Packages["q"].DeclaredItems
        self.assertIsInstance(signal.Subtype.Name, SelectedName)
        self.assertEqual(f"signal s : {subtypeIndication};\n", VHDLWriter().Format(signal))

        return signal

    def test_Scalar(self) -> None:
        signal = self.parse("work.p.int range 0 to 7")

        self.assertIsInstance(signal.Subtype, ConstrainedScalarSubtypeSymbol)
        self.assertEqual("work.p.int", str(signal.Subtype.Name))

    def test_Array(self) -> None:
        signal = self.parse("ieee.std_logic_1164.std_logic_vector(7 downto 0)")

        self.assertIsInstance(signal.Subtype, ConstrainedArraySubtypeSymbol)
        self.assertEqual("ieee.std_logic_1164.std_logic_vector", str(signal.Subtype.Name))

    def test_Record(self) -> None:
        signal = self.parse("p.rec(data(7 downto 0))")

        self.assertIsInstance(signal.Subtype, ConstrainedRecordSubtypeSymbol)
        self.assertEqual("p.rec", str(signal.Subtype.Name))

    def test_ResolutionIndication(self) -> None:
        signal = self.parse("work.p.resolve work.p.bit4")

        self.assertIsInstance(signal.Subtype, SimpleSubtypeSymbol)
        self.assertEqual("work.p.bit4", str(signal.Subtype.Name))
