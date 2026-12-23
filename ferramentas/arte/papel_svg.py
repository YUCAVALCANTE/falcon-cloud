"""Texturas de papel em SVG (fundo das telas)."""
def textura(cor, nome, sem_vincos=False):
    v = "" if sem_vincos else ('<g stroke="#fff" stroke-opacity=".35" stroke-width="1"><path d="M0 120 L400 220"/><path d="M260 0 L180 400"/></g>'
                               '<g stroke="#000" stroke-opacity=".05" stroke-width="1" transform="translate(1 1)"><path d="M0 120 L400 220"/><path d="M260 0 L180 400"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">
<filter id="p" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" stitchTiles="stitch" result="g"/>
<feColorMatrix in="g" type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .5 -.1" result="gr"/>
<feTurbulence type="fractalNoise" baseFrequency=".012 .22" numOctaves="2" seed="9" stitchTiles="stitch" result="f"/>
<feColorMatrix in="f" type="matrix" values="0 0 0 0 .45  0 0 0 0 .42  0 0 0 0 .38  0 0 0 .2 -.06" result="fib"/>
<feBlend in="gr" in2="SourceGraphic" mode="multiply" result="a"/><feBlend in="fib" in2="a" mode="multiply" result="b"/>
<feComposite in="b" in2="SourceGraphic" operator="in"/></filter>
<rect width="400" height="400" fill="{cor}" filter="url(#p)"/>{v}</svg>'''
