"""Sphinx configuration for the UChicago DSI Cluster onboarding docs.

Uses Furo with mggg/GerryChain's ``blush-blue`` palette and injects both the sidebar toctree
(into ``README.md``) and collapsible ``literalinclude`` blocks for the Slurm example scripts
(into ``Slurm_examples/README.md``) at build time so every Markdown file stays clean when viewed
directly on GitHub.
"""

import sys
from pathlib import Path

from pygments.lexers.special import TextLexer
from sphinx.application import Sphinx

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _pygments_harbor_blush  # noqa: E402

project = "Using the DSI Cluster as a Member of DDRI"
html_title = "Using the DSI Cluster as a Member of DDRI"
root_doc = "README"
language = "en"

extensions = [
    "myst_parser",
    "sphinx_copybutton",
]

myst_heading_anchors = 4

exclude_patterns = [
    "_build",
    "_sphinx",
    ".git",
    ".github",
    "Thumbs.db",
    ".DS_Store",
]

html_theme = "furo"

# GerryChain's "blush-blue" palette: rose paper, ocean-blue headings/sidebar, maroon links.
_LIGHT_VARS = {
    "color-background-primary": "#f4ebe7",
    "color-background-secondary": "#ecdbd6",
    "color-foreground-primary": "#231412",
    "color-brand-primary": "#00688a",
    "color-brand-content": "#800001",
    "color-admonition-title--note": "#087fc7",
    "color-admonition-title-background--note": "rgba(8, 127, 199, 0.18)",
}

_DARK_VARS = {
    "color-background-primary": "#1d1618",
    "color-background-secondary": "#2b2024",
    "color-foreground-primary": "#f4ebee",
    "color-brand-primary": "#007aa3",
    "color-brand-content": "#ec8383",
    "color-admonition-title--note": "#169bd5",
    "color-admonition-title-background--note": "rgba(22, 155, 213, 0.2)",
}


def _mix_60_40(primary_hex: str, secondary_hex: str) -> str:
    """Blend two 6-digit hex colors in a 60/40 ratio to match the sidebar surface."""
    channels = [
        round(0.6 * int(primary_hex[i : i + 2], 16) + 0.4 * int(secondary_hex[i : i + 2], 16))
        for i in (1, 3, 5)
    ]
    return "#" + "".join(f"{value:02x}" for value in channels)


_pygments_harbor_blush.HarborBlushLightStyle.background_color = _mix_60_40(
    _LIGHT_VARS["color-background-primary"], _LIGHT_VARS["color-background-secondary"]
)
_pygments_harbor_blush.HarborBlushDarkStyle.background_color = _mix_60_40(
    _DARK_VARS["color-background-primary"], _DARK_VARS["color-background-secondary"]
)

html_theme_options = {
    "light_css_variables": _LIGHT_VARS,
    "dark_css_variables": _DARK_VARS,
    "source_repository": "https://github.com/peterrrock2/getting-started-on-the-hpc/",
    "source_branch": "main",
    "source_directory": "",
}

pygments_style = "_pygments_harbor_blush.HarborBlushLightStyle"
pygments_dark_style = "_pygments_harbor_blush.HarborBlushDarkStyle"

html_static_path = [str(Path(__file__).resolve().parent / "_static")]
html_css_files = ["css/custom.css"]

_HIDDEN_TOCTREE = """

```{toctree}
:hidden:
:caption: Getting Connected

Windows (PowerShell) <SSH_on_Windows>
Mac or Linux (Terminal) <SSH_on_Mac_and_Linux>
SSH Shortcuts <SSH_shortcuts>
```

```{toctree}
:hidden:
:caption: Cluster Basics

Unix Commands <Unix_Commands>
Folder Structure & Quotas <HPC_folder_structure>
Moving Files <Moving_files_to_and_from_the_cluster>
```

```{toctree}
:hidden:
:caption: Software Environments

Python with uv <Python_with_uv>
Miniforge (Conda) <Miniforge>
```

```{toctree}
:hidden:
:caption: Running Work

Slurm Batch Jobs <Slurm>
Slurm Worked Examples <Slurm_examples/README>
VS Code Remote-SSH <Linking_VSCode_to_DSI>
```

```{toctree}
:hidden:
:caption: Help

Setup Walkthrough (MacOS) <MacOS_setup_walkthrough>
Setup Walkthrough (Windows) <Windows_setup_walkthrough>
Troubleshooting <Troubleshooting>
```
"""

# Maps each Example heading prefix in Slurm_examples/README.md to its embedded source files.
_SLURM_EXAMPLE_INCLUDES: list[tuple[str, list[tuple[str, str]]]] = [
    ("## Example 1:", [("ex1_simple_slurm.sh", "bash")]),
    (
        "## Example 2:",
        [
            ("ex2_running_subscripts.sh", "bash"),
            ("ex2_example_child_script.sh", "bash"),
        ],
    ),
    (
        "## Example 3:",
        [
            ("ex3_example_argument_script.sh", "bash"),
            ("ex3_running_subscripts_with_arguments.sh", "bash"),
            ("ex3_example_child_script_with_arguments.sh", "bash"),
        ],
    ),
    (
        "## Example 4:",
        [
            ("ex4_cli_example.py", "python"),
            ("ex4_running_subscripts_with_python_clis.sh", "bash"),
            ("ex4_example_python_run_script_with_arguments.sh", "bash"),
        ],
    ),
    (
        "## Example 5:",
        [
            ("ex5_params.csv", "text"),
            ("ex5_submit_wave.sh", "bash"),
            ("ex5_worker.sh", "bash"),
            ("ex5_wave_worker.py", "python"),
        ],
    ),
]


def _render_example_dropdowns(files: list[tuple[str, str]]) -> str:
    """Build collapsible literalinclude blocks for one example section."""
    blocks = []

    for filename, lexer in files:
        blocks.append(
            f'<details class="example-script">\n'
            f"<summary>View <code>{filename}</code></summary>\n\n"
            f"```{{literalinclude}} {filename}\n"
            f":language: {lexer}\n"
            f"```\n\n"
            f"</details>"
        )

    return "\n\n".join(blocks)


def _inject_example_includes(markdown: str) -> str:
    """Insert collapsible script embeds at the end of each Example section."""
    lines = markdown.splitlines()
    example_starts: list[tuple[int, list[tuple[str, str]]]] = []

    for idx, line in enumerate(lines):
        for prefix, files in _SLURM_EXAMPLE_INCLUDES:
            if line.startswith(prefix):
                example_starts.append((idx, files))
                break

    if not example_starts:
        return markdown

    # Insert from bottom to top so earlier line indices remain valid.
    for pos in range(len(example_starts) - 1, -1, -1):
        start_idx, files = example_starts[pos]
        next_idx = example_starts[pos + 1][0] if pos + 1 < len(example_starts) else len(lines)

        insert_at = next_idx
        for scan in range(next_idx - 1, start_idx, -1):
            if lines[scan].strip() == "---":
                insert_at = scan
                break

        snippet = ["", _render_example_dropdowns(files), ""]
        lines[insert_at:insert_at] = snippet

    return "\n".join(lines) + "\n"


def _on_source_read(app: Sphinx, docname: str, source: list[str]) -> None:
    """Inject sidebar toctrees and example script embeds during Sphinx builds."""
    if docname == "README":
        source[0] = source[0] + _HIDDEN_TOCTREE
    elif docname == "Slurm_examples/README":
        source[0] = _inject_example_includes(source[0])


def _write_pages_redirect(app: Sphinx, exception: Exception | None) -> None:
    """Write index.html and .nojekyll into the HTML output for GitHub Pages."""
    if exception is not None or app.builder.name != "html":
        return

    outdir = Path(app.outdir)
    (outdir / ".nojekyll").write_text("", encoding="utf-8")
    (outdir / "index.html").write_text(
        "<!doctype html>\n"
        '<html lang="en">\n'
        "  <head>\n"
        '    <meta charset="utf-8" />\n'
        '    <meta http-equiv="refresh" content="0; url=README.html" />\n'
        '    <link rel="canonical" href="README.html" />\n'
        "    <title>Using the Cluster in DDRI</title>\n"
        "  </head>\n"
        "  <body>\n"
        '    <p>Redirecting to <a href="README.html">Using the Cluster in DDRI</a>.</p>\n'
        "  </body>\n"
        "</html>\n",
        encoding="utf-8",
    )


def setup(app: Sphinx) -> None:
    """Register Sphinx hooks and the ssh-config lexer alias."""
    app.add_lexer("ssh-config", TextLexer)
    app.connect("source-read", _on_source_read)
    app.connect("build-finished", _write_pages_redirect)
