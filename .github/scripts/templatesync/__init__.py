# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The Template Sync engine, one concern to a module, loaded through
template-sync.py beside this folder.

Nothing imports this package by name. template-sync.py is the script the
composite action runs and the module every caller loads by path: it loads
these modules afresh on every load and copies every name in them onto
itself, and its header says which module holds what.
"""
