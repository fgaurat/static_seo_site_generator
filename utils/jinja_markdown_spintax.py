#!/usr/bin/env python
import os
import sys
from pprint import pprint
import json
import logging

from jinja2 import Environment, BaseLoader
from pySpintax import spin
import markdown as md
import bleach
import random
from typing import Dict, Any, Iterable

MD_EXTENSIONS = [
    "extra",        # tables, fenced_code, etc.
    "sane_lists",
    "smarty",       # guillemets typographiques
    # "toc",          # table des matières si besoin
    "attr_list",    # {#id .class} dans le MD
]
MD_EXTENSION_CONFIGS = {
    "toc": {"permalink": True}
}

def md_to_html(markdown_text: str, sanitize: bool = False) -> str:
    html = md.markdown(markdown_text, extensions=MD_EXTENSIONS, extension_configs=MD_EXTENSION_CONFIGS)
    if not sanitize:
        return html
    # Liste blanche raisonnable (ajuste selon ton besoin)
    allowed_tags = bleach.sanitizer.ALLOWED_TAGS | {"p","h1","h2","h3","h4","h5","h6","table","thead","tbody","tr","th","td","hr","pre","code","span","img"}
    allowed_attrs = {"*": ["id", "class"], "a": ["href","title","name"], "img": ["src","alt","title"]}
    return bleach.clean(html, tags=allowed_tags, attributes=allowed_attrs, strip=True)


# Set up logging
logging.basicConfig(level=logging.INFO)

def render_jinja(template_str: str, data: Dict[str, Any]) -> str:
    env = Environment(
        loader=BaseLoader(),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
        variable_start_string='[[',
        variable_end_string=']]',
    )
    return env.from_string(template_str).render(**data)

def spin_with_seed(text: str, seed: int | None = None) -> str:
    """
    pyspintax utilise le module random standard.
    On fixe la seed puis on restore l'état pour ne pas polluer le reste du code.
    """
    state = random.getstate()
    try:
        if seed is not None:
            random.seed(seed)
        return spin(text)  # gère la récursivité { {a|b}|c }
    finally:
        random.setstate(state)

def generate_variations(tpl_str: str, data: Dict[str, Any], n: int = 3, base_seed: int = 2025) -> Iterable[str]:
    rendered = render_jinja(tpl_str, data)
    for i in range(n):
        yield spin_with_seed(rendered, seed=base_seed + i)


def main():
    md_file = "monte-escalier.fr/ville_template_spintax.md"
    template_md = open(md_file, "r", encoding="utf-8").read()
    data = {
        "city": "Auxon",
        "dept_name": "Aube",
        "dept_code": "10",
        "region": "Grand Est",
        "population": 1040,
        "nearby": ["Ervy-le-Châtel"],
    }

    for i, variant in enumerate(generate_variations(template_md, data, n=3, base_seed=1337), 1):
        out_html = f"auxon_variant_{i}.html"
        print("→", out_html)
        with open(out_html, "w", encoding="utf-8") as f:
            f.write(md_to_html(variant))

if __name__ == '__main__':
    main()