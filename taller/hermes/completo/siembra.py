#!/command/with-contenv /opt/hermes/.venv/bin/python
"""Corre antes de que arranque Hermes. La primera vez deja la configuración y el carácter; después solo pone al día
el cerebro (Claude o el modelo local) y únicamente si Agus no eligió otro en el panel."""
import os, shutil, yaml
D = '/opt/data/'; C, E = D + 'config.yaml', os.environ
if not os.path.exists(D + '.canal'):
    shutil.copyfile('/config-canal.yaml', C); shutil.copyfile('/alma-canal.md', D + 'SOUL.md'); open(D + '.canal', 'w').close()
with open(C, encoding='utf8') as f: c = yaml.safe_load(f) or {}
m = c.get('model')
if isinstance(m, dict) and str(m.get('base_url', '')).startswith('http://host.docker.internal:'):
    m.update(provider=E['CANAL_PROVEEDOR'], default=E['CANAL_MODELO'], base_url=E['CANAL_URL'], api_key='${CANAL_CLAVE}', context_length=int(E['CANAL_CONTEXTO']))
    with open(C + '.tmp', 'w', encoding='utf8') as f: yaml.safe_dump(c, f, allow_unicode=True, sort_keys=False)
    os.replace(C + '.tmp', C)
for x in ('', '.canal', 'SOUL.md', 'config.yaml'): shutil.chown(D + x, 'hermes', 'hermes')
