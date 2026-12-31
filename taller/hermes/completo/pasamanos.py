"""Lleva el panel (que Hermes sirve solo adentro del contenedor) al puerto que Docker publica en 127.0.0.1 de esta PC.
No abre nada: el panel sigue pidiendo su enlace de un solo uso."""
import asyncio
async def copia(r, w):
    try:
        while b := await r.read(65536): w.write(b); await w.drain()
    except OSError: pass
    finally: w.close()
async def atiende(r, w):
    try: r2, w2 = await asyncio.open_connection('127.0.0.1', 9120)
    except OSError: return w.close()
    await asyncio.gather(copia(r, w2), copia(r2, w))
async def main():
    async with await asyncio.start_server(atiende, '0.0.0.0', 9121) as s: await s.serve_forever()
asyncio.run(main())
