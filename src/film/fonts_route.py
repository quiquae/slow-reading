import os
F = '/home/claude/fonts/node_modules/@fontsource'
FONTS = {  # family, style -> file
    ('IM Fell English', 'normal'): f'{F}/im-fell-english/files/im-fell-english-latin-400-normal.woff2',
    ('IM Fell English', 'italic'): f'{F}/im-fell-english/files/im-fell-english-latin-400-italic.woff2',
    ('IM Fell English SC', 'normal'): f'{F}/im-fell-english-sc/files/im-fell-english-sc-latin-400-normal.woff2',
    ('IM Fell DW Pica', 'normal'): f'{F}/im-fell-dw-pica/files/im-fell-dw-pica-latin-400-normal.woff2',
    ('IM Fell DW Pica', 'italic'): f'{F}/im-fell-dw-pica/files/im-fell-dw-pica-latin-400-italic.woff2',
    ('Homemade Apple', 'normal'): f'{F}/homemade-apple/files/homemade-apple-latin-400-normal.woff2',
    ('Reenie Beanie', 'normal'): f'{F}/reenie-beanie/files/reenie-beanie-latin-400-normal.woff2',
    ('La Belle Aurore', 'normal'): f'{F}/la-belle-aurore/files/la-belle-aurore-latin-400-normal.woff2',
    ('Cedarville Cursive', 'normal'): f'{F}/cedarville-cursive/files/cedarville-cursive-latin-400-normal.woff2',
}
CSS = ''.join(f'@font-face{{font-family:"{fam}";font-style:{st};font-weight:400;font-display:block;src:url(https://fonts.gstatic.com/local/{os.path.basename(p)}) format("woff2")}}' for (fam, st), p in FONTS.items())

def setup_fonts(ctx):
    def css(route): route.fulfill(status=200, content_type='text/css', body=CSS)
    def font(route): route.fulfill(status=200, content_type='font/woff2', path=next(p for p in FONTS.values() if route.request.url.endswith(os.path.basename(p))))
    ctx.route('https://fonts.googleapis.com/**', css); ctx.route('https://fonts.gstatic.com/local/**', font)
