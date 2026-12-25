#!/usr/bin/env python3
"""Inject the REXO Compose home header into the pinned v2rayNG source."""
import os
import sys

if len(sys.argv) != 3:
    raise SystemExit("Usage: apply_rexo_ui.py <source-root> <RexoHomeHeader.kt>")

src = os.path.abspath(sys.argv[1])
header_source = os.path.abspath(sys.argv[2])
main_file = os.path.join(
    src, "V2rayNG", "app", "src", "main", "java", "com", "v2ray", "ang",
    "ui", "mobile", "main", "component", "MainScreen.kt"
)
header_target = os.path.join(os.path.dirname(main_file), "RexoHomeHeader.kt")

if not os.path.isfile(main_file):
    raise SystemExit("MainScreen.kt not found: " + main_file)
if not os.path.isfile(header_source):
    raise SystemExit("RexoHomeHeader.kt not found: " + header_source)

with open(header_source, encoding="utf-8") as f:
    header = f.read()
with open(header_target, "w", encoding="utf-8") as f:
    f.write(header)

with open(main_file, encoding="utf-8") as f:
    main = f.read()

call = """                        RexoHomeHeader(
                            isRunning = isRunning,
                            displayText = displayText,
                            onAction = onAction
                        )
"""
if "RexoHomeHeader(" not in main:
    needle = """                    ) {
                        if (groups.size > 1) {
"""
    if needle not in main:
        raise SystemExit("Could not locate the MainScreen insertion point; source may have changed.")
    main = main.replace(needle, """                    ) {
""" + call + """                        if (groups.size > 1) {
""", 1)
    with open(main_file, "w", encoding="utf-8") as f:
        f.write(main)

print("REXO Compose home header installed.")
