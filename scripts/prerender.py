import argparse
import cairosvg
import django
from django.conf import settings
from django.template.loader import get_template
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from packages.core.lang import LANGUAGES
import hashlib
import json

_templates = [
    'site/prerendered/head_includes.html',
    'site/prerendered/body_includes.html',
    'site/prerendered/error_head_includes.html',
    'site/prerendered/webmanifest.json',
]

def _generate_png(input: str, size: int, output: Path):
    cairosvg.svg2png(
        bytestring=input,
        write_to=str(output),
        output_width=size,
        output_height=size
    )

def _generate_favicons(output_dir: Path):
    icon_template = get_template(f'favicons/any')
    maskable_template = get_template(f'favicons/maskable')
    rounded_template = get_template(f'favicons/rounded')
    contexts = { lang: { 'text_template': f'./{lang}' } for lang in LANGUAGES }
    plain_svgs = { lang: icon_template.render(context) for lang, context in contexts.items() }
    maskable_svgs = { lang: maskable_template.render(context) for lang, context in contexts.items() }
    rounded_svgs = { lang: rounded_template.render(context) for lang, context in contexts.items() }

    hasher = hashlib.sha256()
    for svg in plain_svgs.values():
        hasher.update(svg.encode())
    for svg in maskable_svgs.values():
        hasher.update(svg.encode())
    for svg in rounded_svgs.values():
        hasher.update(svg.encode())
    favicon_hash = hasher.hexdigest()[:8]

    for lang in LANGUAGES:
        icon = plain_svgs[lang]
        maskable = maskable_svgs[lang]
        rounded = rounded_svgs[lang]

        out_dir = output_dir / lang / favicon_hash
        out_dir.mkdir(parents=True, exist_ok=True)

        _generate_png(icon, 180, out_dir / 'apple-touch-icon.png')
        _generate_png(icon, 192, out_dir / 'favicon-192.png')
        _generate_png(icon, 512, out_dir / 'favicon-512.png')
        _generate_png(maskable, 512, out_dir / 'favicon-maskable.png')

        (out_dir / 'favicon.svg').write_text(rounded)

    return favicon_hash

def _read_manifest(manifest_file: Path):
    if not manifest_file.is_file():
        sys.exit(f'"{manifest_file}" does not exist.')
    text = manifest_file.read_text()
    try:
        return json.loads(text)
    except:
        sys.exit(f'"{manifest_file}" is not a valid json.')

def _render_template(template_path: str, context: dict[str, str]):
    template = get_template(template_path)
    content = template.render(context)
    if template_path.endswith('.json'):
        content = json.dumps(json.loads(content), separators=(',', ':'))
    return (template.origin.name, content)

def _render_templates(context: dict[str, str]):
    return [_render_template(t, context) for t in _templates]

def _configure_django_templates(template_dir: str):
    settings.configure(
        TEMPLATES=[
            {
                'BACKEND': 'django.template.backends.django.DjangoTemplates',
                'DIRS': [template_dir],
                'APP_DIRS': False,
            },
        ]
    )
    django.setup()

class PlaceholderContext(dict[str, str]):
    def __init__(self):
        super().__init__({ 'debug': False })

    def __missing__(self, key):
        return '{{ ' + key + ' }}'

    def __contains__(self, _):
        return True

def _parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--template-dir",
        type=str,
        required=False,
        default=None,
        help="Template directory"
    )
    parser.add_argument(
        "--favicon-dir",
        type=str,
        required=False,
        default=None,
        help="Favicon output directory"
    )
    parser.add_argument(
        "--manifest",
        type=str,
        required=False,
        default=None,
        help="Manifest json from asset compilation"
    )
    parser.add_argument(
        "--dry-run",
        action='store_true',
        default=False,
        help="Do not write to prerendered template folder"
    )
    return parser.parse_args()

def main():
    args = _parse_args()
    template_dir: str | None = args.template_dir
    _configure_django_templates(template_dir)
    manifest_file: str | None = args.manifest
    favicon_dir: str | None = args.favicon_dir
    dry_run: bool = args.dry_run

    context = PlaceholderContext()

    if manifest_file:
        manifest = _read_manifest(Path(manifest_file))
        context['js_script'] = manifest['script.js'].strip('/')
        context['css_style'] = manifest['style.css'].strip('/')
        context['css_noscript'] = manifest['noscript.css'].strip('/')
        context['css_error'] = manifest['error.css'].strip('/')

    if favicon_dir:
        favicon_hash = _generate_favicons(Path(favicon_dir))
        context['favicon_hash'] = favicon_hash

    templates = _render_templates(context)

    if dry_run:
        print(templates)
    else:
        for template_path, content in templates:
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(content)

if __name__ == '__main__':
    main()
