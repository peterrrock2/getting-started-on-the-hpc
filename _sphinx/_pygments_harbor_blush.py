"""Custom Harbor Blush Pygments styles for the Furo documentation theme.

Ported from mggg/GerryChain's ``blush-blue`` palette: ocean-blue keywords, maroon functions and
classes, deep-green strings, and rose-tinted code surfaces that ``conf.py`` binds to the sidebar
surface mix at build time.
"""

from pygments.style import Style
from pygments.token import (
    Comment,
    Error,
    Generic,
    Keyword,
    Name,
    Number,
    Operator,
    String,
    Token,
)


class HarborBlushLightStyle(Style):
    """Light-mode Pygments style paired with the blush-blue Furo palette."""

    name = "harbor-blush-light"
    background_color = "#efe4df"
    highlight_color = "#e4d1c9"
    styles = {
        Token: "#1f1a12",
        Comment: "italic #6a6052",
        Comment.Preproc: "noitalic #045e7e",
        Keyword: "bold #045e7e",
        Keyword.Type: "nobold #5f4322",
        Keyword.Constant: "bold #dc7000",
        Operator: "#59503e",
        Operator.Word: "bold #045e7e",
        Name.Builtin: "bold #970301",
        Name.Function: "bold #970301",
        Name.Class: "bold #970301",
        Name.Namespace: "bold #970301",
        Name.Exception: "bold #dd0000",
        Name.Variable: "#1f1a12",
        Name.Constant: "#5f4322",
        Name.Decorator: "#970301",
        Name.Attribute: "#970301",
        Name.Tag: "bold #136c3d",
        String: "bold #136c3d",
        String.Doc: "italic #6a6052",
        String.Escape: "bold #045e7e",
        Number: "bold #504a88",
        Generic.Heading: "bold #1f1a12",
        Generic.Subheading: "bold #045e7e",
        Generic.Deleted: "#a13508",
        Generic.Inserted: "#136c3d",
        Generic.Error: "#a13508",
        Generic.Emph: "italic",
        Generic.Strong: "bold",
        Generic.Prompt: "bold #6a6052",
        Error: "border:#a13508",
    }


class HarborBlushDarkStyle(Style):
    """Dark-mode Pygments style paired with the blush-blue Furo palette."""

    name = "harbor-blush-dark"
    background_color = "#221a1c"
    highlight_color = "#302427"
    line_number_color = "inherit"
    line_number_background_color = "transparent"
    styles = {
        Token: "#f0eeea",
        Comment: "italic #9d9284",
        Comment.Preproc: "noitalic #008ab8",
        Keyword: "bold #008ab8",
        Keyword.Type: "nobold #c68e35",
        Keyword.Constant: "bold #e86d2e",
        Operator: "#bfb5a6",
        Operator.Word: "bold #008ab8",
        Name.Builtin: "bold #cc4b4b",
        Name.Function: "bold #cc4b4b",
        Name.Class: "bold #cc4b4b",
        Name.Namespace: "bold #cc4b4b",
        Name.Exception: "bold #c8a219",
        Name.Variable: "#f0eeea",
        Name.Constant: "#c68e35",
        Name.Decorator: "#cc4b4b",
        Name.Attribute: "#cc4b4b",
        Name.Tag: "bold #3fa868",
        String: "bold #3fa868",
        String.Doc: "italic #9d9284",
        String.Escape: "bold #008ab8",
        Number: "bold #8d87d0",
        Generic.Heading: "bold #f0eeea",
        Generic.Subheading: "bold #008ab8",
        Generic.Deleted: "#e86d2e",
        Generic.Inserted: "#3fa868",
        Generic.Error: "#e86d2e",
        Generic.Emph: "italic",
        Generic.Strong: "bold",
        Generic.Prompt: "bold #9d9284",
        Error: "border:#e86d2e",
    }
