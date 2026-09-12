from PIL import Image
import os

img_dir = r'c:\Users\EPSILON\Desktop\dev\pesago\frontend\public\images'
pub = r'c:\Users\EPSILON\Desktop\dev\pesago\frontend\public'


def make_transparent(src, dst, mode='black', threshold=40):
    im = Image.open(src).convert('RGBA')
    pixels = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if mode == 'black':
                if r < threshold and g < threshold and b < threshold:
                    pixels[x, y] = (r, g, b, 0)
            elif mode == 'white':
                if r > 255 - threshold and g > 255 - threshold and b > 255 - threshold:
                    pixels[x, y] = (r, g, b, 0)
            elif mode == 'navy':
                if b > r and b > g and r < 60 and g < 80 and b < 120:
                    pixels[x, y] = (r, g, b, 0)
    im.save(dst, 'PNG')
    print(f'Wrote {dst} ({im.size})')


# Transparent for dark UI (from black-bg wordmark)
make_transparent(
    os.path.join(img_dir, 'logo-pesacore-sf.png'),
    os.path.join(img_dir, 'logo-pesacore-dark-sf.png'),
    mode='black',
    threshold=35,
)

# Transparent for light UI (from white-bg wordmark)
make_transparent(
    os.path.join(img_dir, 'logo-pesacore-light.png'),
    os.path.join(img_dir, 'logo-pesacore-light-sf.png'),
    mode='white',
    threshold=30,
)

# Remove navy bg from dark logo
make_transparent(
    os.path.join(img_dir, 'logo-pesacore-dark.png'),
    os.path.join(img_dir, 'logo-pesacore-dark-nobg.png'),
    mode='navy',
    threshold=40,
)

# Primary app logo on light surfaces
light_sf = Image.open(os.path.join(img_dir, 'logo-pesacore-light-sf.png'))
light_sf.save(os.path.join(img_dir, 'logo-pesacore.png'))
light_sf.save(os.path.join(img_dir, 'logo-pesago.png'))

icon = Image.open(os.path.join(img_dir, 'logo-pesacore-icon-sf.png')).convert('RGBA')
navy = (16, 42, 67, 255)  # #102A43


def fit_icon(size, bg=None):
    canvas = Image.new('RGBA', (size, size), bg if bg else (0, 0, 0, 0))
    margin = int(size * 0.12)
    target = size - 2 * margin
    icon_resized = icon.copy()
    icon_resized.thumbnail((target, target), Image.Resampling.LANCZOS)
    x = (size - icon_resized.width) // 2
    y = (size - icon_resized.height) // 2
    canvas.paste(icon_resized, (x, y), icon_resized)
    return canvas


for size, rel in [
    (32, os.path.join(img_dir, 'favicon-32.png')),
    (64, os.path.join(img_dir, 'favicon-64.png')),
    (32, os.path.join(img_dir, 'favicon.png')),
    (180, os.path.join(img_dir, 'flavicon.png')),
    (180, os.path.join(pub, 'apple-touch-icon.png')),
    (192, os.path.join(pub, 'pwa-192x192.png')),
    (512, os.path.join(pub, 'pwa-512x512.png')),
]:
    fit_icon(size, bg=navy).save(rel)
    print(f'icon {size} -> {rel}')

for name in [
    'logo-pesacore.png',
    'logo-pesacore-light-sf.png',
    'logo-pesacore-dark-sf.png',
    'logo-pesacore-icon-sf.png',
]:
    im = Image.open(os.path.join(img_dir, name))
    print(name, im.mode, im.size, im.getpixel((0, 0)))

print('Done')
