"""Builds the self-contained viewer (GLB embedded as base64) from viewer_template.html.
Usage: python 04_viewer.py <model.glb> <out.html> [--title T] [--subtitle S]   (title/subtitle are pt-BR UI text)
"""
import argparse, base64, html, os

ap = argparse.ArgumentParser()
ap.add_argument('glb'); ap.add_argument('out')
ap.add_argument('--title', default='Personagem 3D')
ap.add_argument('--subtitle', default='Gerado a partir de uma imagem, texturizado em PBR, com rig e animações.')
a = ap.parse_args()
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'viewer_template.html'), encoding='utf-8').read()
b64 = base64.b64encode(open(a.glb, 'rb').read()).decode('ascii')
out = (tpl.replace('__TITLE__', html.escape(a.title)).replace('__SUBTITLE__', html.escape(a.subtitle))
          .replace('__GLB_BASE64__', b64))
open(a.out, 'w', encoding='utf-8').write(out)
print('HTML_OK', a.out, f'{os.path.getsize(a.out) / 1e6:.1f} MB')
